#!/usr/bin/env python3
"""Generate deterministic synthetic fixture overlays into fixtures/dev-content/<profile>/."""

from __future__ import annotations

import argparse
import datetime as dt
import shutil
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT_SRC = ROOT / "content"
FIXTURES_OUT = ROOT / "fixtures" / "dev-content"

PALETTE = [
    (0x2A, 0x15, 0x70),  # deep indigo
    (0x45, 0x35, 0xC7),  # primary indigo
    (0x0B, 0x4F, 0x47),  # kampus teal
    (0x7A, 0x2E, 0x0B),  # budaya terracotta
    (0x1F, 0x5A, 0x1A),  # beasiswa green
    (0x7A, 0x17, 0x44),  # opini plum
]


def write_solid_png(path: Path, rgb: tuple[int, int, int], width: int = 1200, height: int = 675) -> None:
    """Write a deterministic 16:9 solid-color PNG using stdlib zlib/struct."""
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    row = b"\x00" + bytes(rgb) * width
    raw = row * height
    idat = zlib.compress(raw, level=6)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def reset_overlay_content(profile: str) -> Path:
    dest_root = FIXTURES_OUT / profile
    dest_content = dest_root / "content"
    if dest_content.exists():
        shutil.rmtree(dest_content)
    shutil.copytree(CONTENT_SRC, dest_content)
    # Remove any non-fixture entries except _index.md and redaksi.md
    for sub in ("artikel", "agenda", "pengumuman"):
        sub_dir = dest_content / sub
        if sub_dir.exists():
            for p in list(sub_dir.iterdir()):
                if p.name != "_index.md":
                    if p.is_dir():
                        shutil.rmtree(p)
                    else:
                        p.unlink()
    penulis_dir = dest_content / "penulis"
    if penulis_dir.exists():
        for p in list(penulis_dir.iterdir()):
            if p.name not in ("_index.md", "redaksi.md"):
                p.unlink()
    return dest_content


def write_author(
    dest_content: Path,
    *,
    author_id: str,
    title: str,
    bidang: str,
    jabatan: str,
    angkatan: int,
    role: str = "author",
    github_login: str = "",
    bio: str = "",
    instagram: str = "",
    tiktok: str = "",
    foto: str = "",
) -> None:
    foto_line = f'foto = "{foto}"\n' if foto else ""
    text = f"""+++
title = "{title}"
slug = "{author_id}"

[extra]
author_id = "{author_id}"
{foto_line}bidang = "{bidang}"
jabatan = "{jabatan}"
angkatan = {angkatan}
role = "{role}"
github_login = "{github_login}"
bio = "{bio}"
instagram = "{instagram}"
tiktok = "{tiktok}"
anggota_id = ""
fixture = true
+++
"""
    (dest_content / "penulis" / f"{author_id}.md").write_text(text, encoding="utf-8")


def write_sorotan(dest_root: Path, slugs: list[str]) -> None:
    data_dir = dest_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    items = ", ".join(f'"{s}"' for s in slugs)
    (data_dir / "sorotan.toml").write_text(f"slugs = [{items}]\n", encoding="utf-8")


def write_article(
    dest_content: Path,
    *,
    slug: str,
    title: str,
    description: str,
    date_str: str,
    kategori: str,
    author_id: str,
    rgb: tuple[int, int, int],
    long_body: bool = True,
) -> None:
    folder = dest_content / "artikel" / slug
    folder.mkdir(parents=True, exist_ok=True)
    write_solid_png(folder / "cover.png", rgb)

    if long_body:
        body = (
            "Ini paragraf uji pertama untuk memeriksa tipografi, jarak antarbaris, dan keterbacaan di layar seluler.\n\n"
            "## Subjudul Bagian Uji\n\n"
            "Ini paragraf uji kedua yang menjelaskan latar belakang topik secara ringkas dan jelas tanpa konten prototipe.\n\n"
            "> \"Ini kutipan uji untuk memeriksa gaya blok kutipan pada halaman detail artikel.\"\n\n"
            "- Poin daftar uji pertama untuk memeriksa tata letak daftar.\n"
            "- Poin daftar uji kedua untuk memastikan konsistensi spasi.\n\n"
            "Ini paragraf penutup uji untuk memverifikasi bilah progres baca di bagian atas layar.\n"
        )
    else:
        body = (
            "Ini paragraf uji singkat untuk memeriksa tampilan artikel ringkas.\n\n"
            "Ini paragraf penutup uji kedua agar panjang teks tetap ringkas.\n"
        )

    text = f"""+++
title = "{title}"
description = "{description}"
date = {date_str}
slug = "{slug}"
draft = false

[taxonomies]
kategori = ["{kategori}"]

[extra]
author_id = "{author_id}"
cover = "cover.png"
cover_alt = "Gambar warna datar uji untuk {slug}."
fixture = true
+++

{body}"""
    (folder / "index.md").write_text(text, encoding="utf-8")


def write_agenda(
    dest_content: Path,
    *,
    slug: str,
    title: str,
    description: str,
    event_date: str,
    event_time: str,
    location: str,
) -> None:
    text = f"""+++
title = "{title}"
description = "{description}"

[extra]
event_date = {event_date}
event_time = "{event_time}"
location = "{location}"
fixture = true
+++

Detail agenda uji untuk verifikasi tampilan daftar agenda.
"""
    (dest_content / "agenda" / f"{slug}.md").write_text(text, encoding="utf-8")


def write_pengumuman(
    dest_content: Path,
    *,
    slug: str,
    title: str,
    description: str,
    date_str: str,
    pinned: bool,
) -> None:
    text = f"""+++
title = "{title}"
description = "{description}"
date = {date_str}

[extra]
pinned = {str(pinned).lower()}
fixture = true
+++

Isi pengumuman uji untuk verifikasi tata letak kartu pengumuman.
"""
    (dest_content / "pengumuman" / f"{slug}.md").write_text(text, encoding="utf-8")


def build_empty(dest_content: Path) -> None:
    # Only redaksi.md remains, with no articles, agenda, or pengumuman.
    write_sorotan(dest_content.parent, [])


def build_one(dest_content: Path) -> None:
    write_author(
        dest_content,
        author_id="2023101",
        title="Penulis Uji 1",
        bidang="Bidang Uji Satu",
        jabatan="Anggota",
        angkatan=2023,
        github_login="uji-satu",
        bio="Profil penulis uji satu untuk verifikasi keadaan satu artikel.",
        instagram="uji_satu",
        tiktok="uji_satu",
    )
    write_article(
        dest_content,
        slug="artikel-uji-01",
        title="Artikel Uji 01 Tentang Kegiatan Kampus",
        description="Ini ringkasan uji satu kalimat untuk memeriksa kartu artikel tunggal di beranda.",
        date_str="2026-12-10",
        kategori="kampus",
        author_id="2023101",
        rgb=PALETTE[1],
        long_body=False,
    )
    write_sorotan(dest_content.parent, ["artikel-uji-01"])


def build_full(dest_content: Path) -> None:
    # Authors covering every state variant
    write_author(
        dest_content,
        author_id="2022101",
        title="Penulis Uji 1",
        bidang="Bidang Uji Satu",
        jabatan="Anggota",
        angkatan=2022,
        github_login="uji-satu",
        bio="Profil penulis uji lengkap dengan bio dan dua tautan media sosial.",
        instagram="uji_satu",
        tiktok="uji_satu",
    )
    write_author(
        dest_content,
        author_id="2023101",
        title="Penulis Uji 2",
        bidang="Bidang Uji Dua",
        jabatan="Anggota",
        angkatan=2023,
        github_login="uji-dua",
        bio="Profil penulis uji dengan satu kontak sosial dan tepat satu artikel.",
        instagram="uji_dua",
        tiktok="",
    )
    write_author(
        dest_content,
        author_id="2024101",
        title="Penulis Uji 3",
        bidang="Bidang Uji Tiga",
        jabatan="Ketua Bidang",
        angkatan=2024,
        github_login="uji-tiga",
        bio="",
        instagram="",
        tiktok="",
    )
    write_author(
        dest_content,
        author_id="2025101",
        title="Penulis Uji 4",
        bidang="Bidang Uji Empat",
        jabatan="Anggota Bidang",
        angkatan=2025,
        github_login="uji-empat",
        bio="Profil penulis uji yang belum memiliki artikel terbit.",
        instagram="uji_empat",
        tiktok="",
    )

    # 27 articles across all 5 categories; 'kampus' has 19 (3 pages at paginate_by=9),
    # overall /artikel/ also has 27 (3 pages at paginate_by=9).
    category_plan = (
        ["kampus"] * 19
        + ["berita"] * 2
        + ["budaya"] * 2
        + ["beasiswa"] * 2
        + ["opini"] * 2
    )
    base_date = dt.date(2026, 12, 13)
    for idx, kat in enumerate(category_plan, start=1):
        num = f"{idx:02d}"
        slug = f"artikel-uji-{num}"
        date_str = (base_date - dt.timedelta(days=idx - 1)).isoformat()

        if idx == 1:
            aid = "2022101"
            long_body = False
        elif idx == 2:
            aid = "2023101"
            long_body = True
        elif idx in (3, 4):
            aid = "2024101"
            long_body = True
        elif idx in (5, 6):
            aid = "redaksi"
            long_body = True
        else:
            aid = "2022101"
            long_body = True

        write_article(
            dest_content,
            slug=slug,
            title=f"Artikel Uji {num} Kategori {kat.capitalize()}",
            description=f"Ringkasan uji ke-{num} untuk memeriksa daftar artikel, paginasi, dan kartu {kat}.",
            date_str=date_str,
            kategori=kat,
            author_id=aid,
            rgb=PALETTE[idx % len(PALETTE)],
            long_body=long_body,
        )

    write_sorotan(
        dest_content.parent,
        ["artikel-uji-01", "artikel-uji-03", "artikel-uji-05", "artikel-uji-07", "artikel-uji-20"],
    )

    # Agenda items relative to today (2 upcoming, 2 past) in WIT context
    today_wit = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).date()
    write_agenda(
        dest_content,
        slug="agenda-uji-mendatang-1",
        title="Agenda Uji Mendatang 01",
        description="Kegiatan uji terjadwal lima hari dari hari ini.",
        event_date=(today_wit + dt.timedelta(days=5)).isoformat(),
        event_time="15:00 WIT",
        location="Aula Uji Satu",
    )
    write_agenda(
        dest_content,
        slug="agenda-uji-mendatang-2",
        title="Agenda Uji Mendatang 02",
        description="Kegiatan uji terjadwal empat belas hari dari hari ini.",
        event_date=(today_wit + dt.timedelta(days=14)).isoformat(),
        event_time="09:30 WIT",
        location="Ruang Pertemuan Uji Dua",
    )
    write_agenda(
        dest_content,
        slug="agenda-uji-lampau-1",
        title="Agenda Uji Lampau 01",
        description="Kegiatan uji yang sudah lewat tujuh hari lalu.",
        event_date=(today_wit - dt.timedelta(days=7)).isoformat(),
        event_time="14:00 WIT",
        location="Lapangan Uji Tiga",
    )
    write_agenda(
        dest_content,
        slug="agenda-uji-lampau-2",
        title="Agenda Uji Lampau 02",
        description="Kegiatan uji yang sudah lewat dua puluh hari lalu.",
        event_date=(today_wit - dt.timedelta(days=20)).isoformat(),
        event_time="19:00 WIT",
        location="Sekretariat Uji",
    )

    # 3 announcements (1 pinned, 2 regular)
    write_pengumuman(
        dest_content,
        slug="pengumuman-uji-disematkan",
        title="Pengumuman Uji Penting Disematkan",
        description="Pengumuman uji yang disematkan di posisi teratas untuk verifikasi status pinned.",
        date_str=today_wit.isoformat(),
        pinned=True,
    )
    write_pengumuman(
        dest_content,
        slug="pengumuman-uji-reguler-1",
        title="Pengumuman Uji Reguler 01",
        description="Pengumuman uji reguler pertama untuk daftar pengumuman.",
        date_str=(today_wit - dt.timedelta(days=3)).isoformat(),
        pinned=False,
    )
    write_pengumuman(
        dest_content,
        slug="pengumuman-uji-reguler-2",
        title="Pengumuman Uji Reguler 02",
        description="Pengumuman uji reguler kedua untuk daftar pengumuman.",
        date_str=(today_wit - dt.timedelta(days=9)).isoformat(),
        pinned=False,
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Generate synthetic dev fixtures.")
    parser.add_argument("--profile", choices=("empty", "one", "full"), required=True)
    args = parser.parse_args(argv)

    dest_content = reset_overlay_content(args.profile)
    if args.profile == "empty":
        build_empty(dest_content)
    elif args.profile == "one":
        build_one(dest_content)
    elif args.profile == "full":
        build_full(dest_content)

    # Copy config.toml into overlay root so validate.py --root fixtures/dev-content/<profile> works standalone
    shutil.copy2(ROOT / "config.toml", FIXTURES_OUT / args.profile / "config.toml")
    print(f"Generated fixture profile '{args.profile}' at {FIXTURES_OUT / args.profile}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
