#!/usr/bin/env python3
"""Validator konten, konfigurasi, privasi, dan kesiapan rilis untuk HIPMMAST Media."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
AUTHOR_ID_RE = re.compile(r"^(redaksi|20[0-9]{2}[1-9](0[1-9]|[1-9][0-9]))$")
GITHUB_LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")
BARE_HANDLE_RE = re.compile(r"^[A-Za-z0-9._]*$")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(
    r"(?:(?<!\w)(?:\+62|62|0)[\s-]?8[0-9]{2,4}[\s-]?[0-9]{3,5}[\s-]?[0-9]{2,5}(?!\w)"
    r"|(?<!\w)\+[1-9][0-9]{1,2}[\s-]?[0-9]{3,4}[\s-]?[0-9]{3,5}(?:[\s-]?[0-9]{2,4})?(?!\w))"
)
SECRET_RE = re.compile(
    r"(?:ghp_[A-Za-z0-9]{20,}"
    r"|github_pat_[A-Za-z0-9_]{20,}"
    r"|gho_[A-Za-z0-9]{20,}"
    r"|ghu_[A-Za-z0-9]{20,}"
    r"|ghs_[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}"
    r"|sk-[A-Za-z0-9]{20,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)

ALLOWED_ROLES = {"author", "admin", "super_admin", "redaksi"}
JABATAN_OPTIONS = [
    "Ketua Umum",
    "Sekretaris Umum",
    "Bendahara Umum",
    "Wakil Bendahara Umum",
    "Ketua Bidang",
    "Sekretaris Bidang",
    "Anggota Bidang",
    "Anggota",
]
ALLOWED_IMAGE_EXTS = {".webp", ".jpg", ".jpeg", ".png", ".avif"}
ALLOWED_AUTHOR_PHOTO_EXTS = {".jpg", ".jpeg", ".webp", ".png"}
MAX_ARTICLE_IMAGE_BYTES = 500 * 1024
MAX_AUTHOR_PHOTO_BYTES = 300 * 1024
MAX_CONTENT_FILE_BYTES = 1024 * 1024


@dataclass
class ValidationError:
    file: str
    field: str
    message: str

    def format_human(self) -> str:
        return f"ERROR [{self.file}] ({self.field}): {self.message}"

    def format_github(self) -> str:
        msg = f"({self.field}) {self.message}".replace("\n", " ")
        return f"::error file={self.file},title=Validasi gagal::{msg}"


def split_front_matter(text: str, rel_path: str) -> tuple[str, str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "+++":
        raise ValueError(f"[{rel_path}] (front_matter): File harus diawali dengan pembatas TOML '+++'.")
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "+++":
            fm_raw = "".join(lines[1:idx])
            body = "".join(lines[idx + 1 :])
            return fm_raw, body
    raise ValueError(f"[{rel_path}] (front_matter): Pembatas penutup TOML '+++' tidak ditemukan.")


def parse_toml_md(path: Path, root: Path, errors: list[ValidationError]) -> tuple[dict, str, str] | None:
    rel = path.relative_to(root).as_posix()
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        errors.append(ValidationError(rel, "encoding", f"File bukan UTF-8 yang valid: {exc}"))
        return None
    try:
        fm_raw, body = split_front_matter(text, rel)
    except ValueError as exc:
        errors.append(ValidationError(rel, "front_matter", str(exc).split(": ", 1)[-1]))
        return None
    try:
        data = tomllib.loads(fm_raw)
    except tomllib.TOMLDecodeError as exc:
        errors.append(ValidationError(rel, "front_matter", f"Format TOML tidak valid: {exc}"))
        return None
    return data, fm_raw, body


def is_valid_date(val: object) -> bool:
    if isinstance(val, (dt.date, dt.datetime)):
        return True
    if isinstance(val, str):
        s = val.strip()
        if not s:
            return False
        try:
            dt.date.fromisoformat(s[:10])
            return len(s) == 10 or "T" in s
        except ValueError:
            return False
    return False


def is_nonempty_str(val: object) -> bool:
    return isinstance(val, str) and bool(val.strip())


def check_no_pii(text: str, rel: str, field_name: str, errors: list[ValidationError]) -> None:
    if EMAIL_RE.search(text):
        errors.append(
            ValidationError(
                rel,
                field_name,
                "Alamat email dilarang berada di dalam konten atau metadata publik.",
            )
        )
    if PHONE_RE.search(text):
        errors.append(
            ValidationError(
                rel,
                field_name,
                "Pola nomor telepon dilarang berada di dalam konten atau metadata publik.",
            )
        )


def check_unknown_keys(
    obj: dict,
    allowed: set[str],
    rel: str,
    prefix: str,
    errors: list[ValidationError],
) -> None:
    for key in obj:
        if key not in allowed:
            full = f"{prefix}.{key}" if prefix else key
            errors.append(
                ValidationError(rel, full, f"Kunci tidak dikenal '{full}' tidak diperbolehkan.")
            )


def validate_repo(root: Path, release: bool = False) -> list[ValidationError]:
    errors: list[ValidationError] = []
    config_path = root / "config.toml"
    if not config_path.exists():
        errors.append(ValidationError("config.toml", "config.toml", "File config.toml tidak ditemukan."))
        return errors

    config_text = config_path.read_text(encoding="utf-8")
    try:
        cfg = tomllib.loads(config_text)
    except tomllib.TOMLDecodeError as exc:
        errors.append(ValidationError("config.toml", "config.toml", f"TOML tidak valid: {exc}"))
        return errors

    extra_cfg = cfg.get("extra", {})
    kategori_list = extra_cfg.get("kategori", [])
    valid_categories = {str(item["slug"]) for item in kategori_list if isinstance(item, dict) and "slug" in item}
    if not valid_categories:
        errors.append(
            ValidationError("config.toml", "extra.kategori", "Daftar kategori di config.toml tidak boleh kosong.")
        )

    content_dir = root / "content"
    if not content_dir.exists():
        errors.append(ValidationError("content", "content", "Direktori content/ tidak ditemukan."))
        return errors

    # 1. File size limit across content/
    for item in sorted(content_dir.rglob("*")):
        if item.is_file():
            rel = item.relative_to(root).as_posix()
            size = item.stat().st_size
            if size > MAX_CONTENT_FILE_BYTES:
                errors.append(
                    ValidationError(
                        rel,
                        "ukuran_file",
                        f"Ukuran file ({size} byte) melebihi batas maksimal 1 MB ({MAX_CONTENT_FILE_BYTES} byte).",
                    )
                )

    # 2. Secret scan across repo (excluding design/, _input/, .tools/, .git/, public/, Sveltia dist)
    scan_roots = ["content", "data", "config.toml", "templates", "static", "scripts", "docs", ".github"]
    for sr in scan_roots:
        sp = root / sr
        if not sp.exists():
            continue
        targets = [sp] if sp.is_file() else [p for p in sorted(sp.rglob("*")) if p.is_file()]
        for p in targets:
            rel_path = p.relative_to(root)
            if any(part in {".git", ".tools", "public", "__pycache__"} for part in rel_path.parts):
                continue
            if rel_path == Path("static/admin/sveltia-cms.js") or Path("static/admin/chunks") in rel_path.parents:
                continue
            if p.suffix.lower() in ALLOWED_IMAGE_EXTS | {".woff2", ".tgz", ".gz", ".zip"}:
                continue
            try:
                txt = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if SECRET_RE.search(txt):
                errors.append(
                    ValidationError(
                        rel_path.as_posix(),
                        "rahasia",
                        "Terdeteksi pola token atau kunci rahasia yang dilarang berada di repositori.",
                    )
                )

    # 3. Validate authors (content/penulis/*.md)
    authors_dir = content_dir / "penulis"
    known_authors: set[str] = set()
    seen_github_logins: dict[str, str] = {}
    if authors_dir.exists():
        for p in sorted(authors_dir.iterdir()):
            if p.name == "_index.md":
                continue
            if p.is_dir():
                errors.append(
                    ValidationError(
                        p.relative_to(root).as_posix(),
                        "struktur",
                        "Subdirektori tidak diperbolehkan di content/penulis/.",
                    )
                )
                continue
            if p.suffix != ".md":
                continue
            rel = p.relative_to(root).as_posix()
            parsed = parse_toml_md(p, root, errors)
            if parsed is None:
                continue
            data, fm_raw, body = parsed
            check_no_pii(fm_raw, rel, "front_matter", errors)
            check_no_pii(body, rel, "body", errors)
            check_unknown_keys(data, {"title", "slug", "extra"}, rel, "", errors)

            if not is_nonempty_str(data.get("title")):
                errors.append(ValidationError(rel, "title", "Nama tampilan penulis (title) wajib diisi."))
            if "slug" in data and data["slug"] != p.stem:
                errors.append(
                    ValidationError(
                        rel,
                        "slug",
                        f"Slug penulis ('{data['slug']}') harus sama dengan nama file ('{p.stem}').",
                    )
                )

            ext = data.get("extra")
            if not isinstance(ext, dict):
                errors.append(ValidationError(rel, "extra", "Tabel [extra] wajib ada pada file penulis."))
                continue
            check_unknown_keys(
                ext,
                {
                    "author_id",
                    "foto",
                    "bidang",
                    "jabatan",
                    "angkatan",
                    "role",
                    "github_login",
                    "bio",
                    "instagram",
                    "tiktok",
                    "anggota_id",
                    "fixture",
                },
                rel,
                "extra",
                errors,
            )

            aid = ext.get("author_id")
            if not is_nonempty_str(aid) or not AUTHOR_ID_RE.match(aid):
                errors.append(
                    ValidationError(
                        rel,
                        "extra.author_id",
                        "Format 7 digit: tahun (4 digit) + angkatan ke- (1-9) + nomor urut (01-99), contoh 2000101. Atau: redaksi.",
                    )
                )
            else:
                if aid != p.stem:
                    errors.append(
                        ValidationError(
                            rel,
                            "extra.author_id",
                            f"extra.author_id ('{aid}') harus sama dengan nama file ('{p.stem}').",
                        )
                    )
                if aid in known_authors:
                    errors.append(
                        ValidationError(rel, "extra.author_id", f"extra.author_id '{aid}' duplikat.")
                    )
                known_authors.add(aid)

            is_redaksi = aid == "redaksi"
            bidang = ext.get("bidang")
            jabatan = ext.get("jabatan")
            if not is_nonempty_str(bidang):
                if not is_redaksi:
                    errors.append(
                        ValidationError(rel, "extra.bidang", "Field extra.bidang wajib diisi untuk anggota.")
                    )
                elif bidang is not None and not isinstance(bidang, str):
                    errors.append(ValidationError(rel, "extra.bidang", "Field extra.bidang harus berupa teks."))
            if not is_redaksi and not is_nonempty_str(jabatan):
                errors.append(
                    ValidationError(rel, "extra.jabatan", "Field extra.jabatan wajib diisi untuk anggota.")
                )
            if isinstance(jabatan, str) and jabatan.strip() != "" and jabatan not in JABATAN_OPTIONS:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.jabatan",
                        f"Field extra.jabatan harus salah satu dari: {', '.join(JABATAN_OPTIONS)}.",
                    )
                )
            elif jabatan is not None and not isinstance(jabatan, str):
                errors.append(ValidationError(rel, "extra.jabatan", "Field extra.jabatan harus berupa teks."))

            angkatan = ext.get("angkatan")
            max_year = dt.date.today().year + 1
            if isinstance(angkatan, bool) or not isinstance(angkatan, int) or not (2000 <= angkatan <= max_year):
                errors.append(
                    ValidationError(
                        rel,
                        "extra.angkatan",
                        f"Field extra.angkatan harus berupa bilangan bulat antara 2000 dan {max_year}.",
                    )
                )

            role = ext.get("role")
            if not isinstance(role, str) or role not in ALLOWED_ROLES:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.role",
                        f"Field extra.role harus salah satu dari: {', '.join(sorted(ALLOWED_ROLES))}.",
                    )
                )

            github_login = ext.get("github_login", "")
            if not isinstance(github_login, str):
                errors.append(
                    ValidationError(rel, "extra.github_login", "Field extra.github_login harus berupa teks.")
                )
            else:
                login_clean = github_login.strip()
                if login_clean != github_login:
                    errors.append(
                        ValidationError(
                            rel,
                            "extra.github_login",
                            "Field extra.github_login tidak boleh mengandung spasi di awal atau akhir.",
                        )
                    )
                elif role in {"author", "admin"} and not login_clean:
                    errors.append(
                        ValidationError(
                            rel,
                            "extra.github_login",
                            "Field extra.github_login wajib diisi untuk peran 'author' atau 'admin'.",
                        )
                    )
                elif login_clean:
                    if not GITHUB_LOGIN_RE.match(login_clean):
                        errors.append(
                            ValidationError(
                                rel,
                                "extra.github_login",
                                "Format extra.github_login harus username GitHub valid (alfanumerik atau tanda hubung tunggal, maks 39 karakter).",
                            )
                        )
                    else:
                        login_lower = login_clean.lower()
                        if login_lower in seen_github_logins:
                            errors.append(
                                ValidationError(
                                    rel,
                                    "extra.github_login",
                                    f"extra.github_login '{login_clean}' duplikat (sama dengan {seen_github_logins[login_lower]}).",
                                )
                            )
                        else:
                            seen_github_logins[login_lower] = rel

            bio = ext.get("bio", "")
            if not isinstance(bio, str):
                errors.append(ValidationError(rel, "extra.bio", "Field extra.bio harus berupa teks."))
            elif len(bio) > 160:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.bio",
                        f"Panjang extra.bio ({len(bio)} karakter) melebihi batas 160 karakter.",
                    )
                )

            for social_field in ("instagram", "tiktok"):
                handle = ext.get(social_field, "")
                if not isinstance(handle, str) or not BARE_HANDLE_RE.match(handle):
                    errors.append(
                        ValidationError(
                            rel,
                            f"extra.{social_field}",
                            f"Field extra.{social_field} harus berupa username polos tanpa '@' atau URL.",
                        )
                    )

            foto = ext.get("foto", "")
            if foto != "":
                if not isinstance(foto, str):
                    errors.append(ValidationError(rel, "extra.foto", "Field extra.foto harus berupa teks."))
                elif not foto.startswith("/img/penulis/"):
                    errors.append(
                        ValidationError(rel, "extra.foto", "Field extra.foto harus diawali dengan /img/penulis/.")
                    )
                else:
                    foto_rel = foto[len("/img/penulis/") :]
                    if (
                        not foto_rel
                        or foto_rel.startswith("/")
                        or "\\" in foto_rel
                        or ".." in foto_rel.split("/")
                        or any(ord(ch) < 32 for ch in foto_rel)
                    ):
                        errors.append(
                            ValidationError(
                                rel,
                                "extra.foto",
                                "Field extra.foto tidak boleh mengandung '..' atau karakter path berbahaya.",
                            )
                        )
                    else:
                        foto_ext = Path(foto_rel).suffix.lower()
                        if foto_ext not in ALLOWED_AUTHOR_PHOTO_EXTS:
                            errors.append(
                                ValidationError(
                                    rel,
                                    "extra.foto",
                                    "Format foto harus JPG, JPEG, WebP, atau PNG (SVG tidak diperbolehkan).",
                                )
                            )
                        else:
                            foto_path = root / "static" / "img" / "penulis" / foto_rel
                            if not foto_path.exists() or not foto_path.is_file():
                                errors.append(
                                    ValidationError(
                                        rel,
                                        "extra.foto",
                                        f"File foto '{foto}' tidak ditemukan di static/img/penulis/.",
                                    )
                                )
                            elif foto_path.stat().st_size > MAX_AUTHOR_PHOTO_BYTES:
                                errors.append(
                                    ValidationError(
                                        rel,
                                        "extra.foto",
                                        f"Ukuran foto '{foto}' ({foto_path.stat().st_size} byte) melebihi batas 300 KB ({MAX_AUTHOR_PHOTO_BYTES} byte).",
                                    )
                                )

            if "anggota_id" in ext and not isinstance(ext["anggota_id"], str):
                errors.append(ValidationError(rel, "extra.anggota_id", "Field extra.anggota_id harus berupa teks."))
            if "fixture" in ext and not isinstance(ext["fixture"], bool):
                errors.append(ValidationError(rel, "extra.fixture", "Field extra.fixture harus berupa boolean."))
            if release and ext.get("fixture") is True:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.fixture",
                        "Konten uji (extra.fixture = true) tidak boleh ada saat rilis.",
                    )
                )

    # 4. Validate articles (content/artikel/<slug>/index.md)
    articles_dir = content_dir / "artikel"
    seen_slugs: set[str] = set()
    published_slugs: set[str] = set()
    if articles_dir.exists():
        for entry in sorted(articles_dir.iterdir()):
            if entry.name == "_index.md":
                continue
            rel_entry = entry.relative_to(root).as_posix()
            if entry.is_file():
                errors.append(
                    ValidationError(
                        rel_entry,
                        "struktur",
                        "Artikel harus menggunakan folder page bundle 'content/artikel/<slug>/index.md'.",
                    )
                )
                continue
            if not entry.is_dir():
                continue

            folder_name = entry.name
            index_md = entry / "index.md"
            if not index_md.exists():
                errors.append(
                    ValidationError(
                        rel_entry,
                        "index.md",
                        f"Folder artikel '{folder_name}' tidak memiliki file index.md.",
                    )
                )
                continue

            rel = index_md.relative_to(root).as_posix()
            parsed = parse_toml_md(index_md, root, errors)
            if parsed is None:
                continue
            data, fm_raw, body = parsed
            check_no_pii(fm_raw, rel, "front_matter", errors)
            check_unknown_keys(
                data,
                {"title", "description", "date", "slug", "draft", "taxonomies", "extra"},
                rel,
                "",
                errors,
            )

            if not is_nonempty_str(data.get("title")):
                errors.append(ValidationError(rel, "title", "Judul artikel (title) wajib diisi."))

            desc = data.get("description")
            if not is_nonempty_str(desc):
                errors.append(ValidationError(rel, "description", "Ringkasan artikel (description) wajib diisi."))
            elif len(desc.strip()) > 200:
                errors.append(
                    ValidationError(
                        rel,
                        "description",
                        f"Panjang description ({len(desc.strip())} karakter) melebihi batas 200 karakter.",
                    )
                )

            if not is_valid_date(data.get("date")):
                errors.append(
                    ValidationError(
                        rel,
                        "date",
                        "Tanggal artikel (date) wajib diisi dengan format tanggal valid (YYYY-MM-DD).",
                    )
                )

            slug = data.get("slug")
            if not is_nonempty_str(slug):
                errors.append(ValidationError(rel, "slug", "Field slug wajib diisi."))
            else:
                if not KEBAB_RE.match(slug):
                    errors.append(
                        ValidationError(
                            rel,
                            "slug",
                            f"Format slug '{slug}' harus kebab-case (huruf kecil, angka, tanda hubung).",
                        )
                    )
                if slug != folder_name:
                    errors.append(
                        ValidationError(
                            rel,
                            "slug",
                            f"Field slug ('{slug}') harus sama dengan nama folder ('{folder_name}').",
                        )
                    )
                if slug in seen_slugs:
                    errors.append(ValidationError(rel, "slug", f"Slug artikel '{slug}' duplikat."))
                seen_slugs.add(slug)

            if not isinstance(data.get("draft"), bool):
                errors.append(
                    ValidationError(rel, "draft", "Field draft wajib ada dan berupa boolean (true/false).")
                )
            elif data.get("draft") is not True and is_nonempty_str(slug):
                published_slugs.add(slug)

            tax = data.get("taxonomies")
            if not isinstance(tax, dict):
                errors.append(ValidationError(rel, "taxonomies", "Tabel [taxonomies] wajib ada."))
            else:
                check_unknown_keys(tax, {"kategori"}, rel, "taxonomies", errors)
                kats = tax.get("kategori")
                if not isinstance(kats, list) or len(kats) != 1 or not isinstance(kats[0], str):
                    errors.append(
                        ValidationError(
                            rel,
                            "taxonomies.kategori",
                            "Field taxonomies.kategori harus berisi tepat satu kategori.",
                        )
                    )
                elif kats[0] not in valid_categories:
                    errors.append(
                        ValidationError(
                            rel,
                            "taxonomies.kategori",
                            f"Kategori '{kats[0]}' tidak terdaftar di config.toml ({', '.join(sorted(valid_categories))}).",
                        )
                    )

            ext = data.get("extra")
            if not isinstance(ext, dict):
                errors.append(ValidationError(rel, "extra", "Tabel [extra] wajib ada."))
                continue
            check_unknown_keys(
                ext,
                {"author_id", "cover", "cover_alt", "fixture"},
                rel,
                "extra",
                errors,
            )

            aid = ext.get("author_id")
            if not is_nonempty_str(aid):
                errors.append(ValidationError(rel, "extra.author_id", "Field extra.author_id wajib diisi."))
            elif aid not in known_authors:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.author_id",
                        f"Penulis dengan author_id '{aid}' tidak ditemukan di content/penulis/.",
                    )
                )

            cover = ext.get("cover")
            if not is_nonempty_str(cover):
                errors.append(ValidationError(rel, "extra.cover", "Field extra.cover wajib diisi."))
            else:
                cover_rel = Path(cover)
                if cover_rel.is_absolute() or ".." in cover_rel.parts:
                    errors.append(
                        ValidationError(
                            rel,
                            "extra.cover",
                            "Path extra.cover harus berada di dalam folder artikel yang sama.",
                        )
                    )
                else:
                    cover_path = (entry / cover_rel).resolve()
                    if not cover_path.exists() or not cover_path.is_file():
                        errors.append(
                            ValidationError(
                                rel,
                                "extra.cover",
                                f"File gambar sampul '{cover}' tidak ditemukan di folder artikel.",
                            )
                        )
                    else:
                        if cover_path.suffix.lower() not in ALLOWED_IMAGE_EXTS:
                            errors.append(
                                ValidationError(
                                    rel,
                                    "extra.cover",
                                    f"Format sampul '{cover_path.suffix}' harus salah satu dari: {', '.join(sorted(ALLOWED_IMAGE_EXTS))}.",
                                )
                            )
                        if cover_path.stat().st_size > MAX_ARTICLE_IMAGE_BYTES:
                            errors.append(
                                ValidationError(
                                    rel,
                                    "extra.cover",
                                    f"Ukuran sampul '{cover}' ({cover_path.stat().st_size} byte) melebihi batas 500 KB ({MAX_ARTICLE_IMAGE_BYTES} byte).",
                                )
                            )

            # Check every image in article folder <= 500 KB
            for asset in sorted(entry.rglob("*")):
                if asset.is_file() and asset.suffix.lower() in ALLOWED_IMAGE_EXTS:
                    if asset.stat().st_size > MAX_ARTICLE_IMAGE_BYTES:
                        errors.append(
                            ValidationError(
                                asset.relative_to(root).as_posix(),
                                "ukuran_gambar",
                                f"Ukuran gambar di folder artikel ({asset.stat().st_size} byte) melebihi batas 500 KB.",
                            )
                        )

            if not is_nonempty_str(ext.get("cover_alt")):
                errors.append(
                    ValidationError(
                        rel,
                        "extra.cover_alt",
                        "Field extra.cover_alt (teks alternatif sampul) wajib diisi.",
                    )
                )

            if "fixture" in ext and not isinstance(ext["fixture"], bool):
                errors.append(ValidationError(rel, "extra.fixture", "Field extra.fixture harus berupa boolean."))
            if release and ext.get("fixture") is True:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.fixture",
                        "Konten uji (extra.fixture = true) tidak boleh ada saat rilis.",
                    )
                )

    # 5. Validate data/sorotan.toml
    sorotan_path = root / "data" / "sorotan.toml"
    sorotan_max = extra_cfg.get("sorotan_max", 5)
    if isinstance(sorotan_max, bool) or not isinstance(sorotan_max, int) or sorotan_max < 1:
        errors.append(
            ValidationError(
                "config.toml",
                "extra.sorotan_max",
                "Field extra.sorotan_max harus berupa bilangan bulat >= 1.",
            )
        )
        sorotan_max_val = 5
    else:
        sorotan_max_val = sorotan_max

    if not sorotan_path.exists():
        errors.append(
            ValidationError(
                "data/sorotan.toml",
                "data/sorotan.toml",
                "File data/sorotan.toml tidak ditemukan.",
            )
        )
    else:
        try:
            sorotan_data = tomllib.loads(sorotan_path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            errors.append(
                ValidationError("data/sorotan.toml", "data/sorotan.toml", f"TOML tidak valid: {exc}")
            )
        else:
            check_unknown_keys(sorotan_data, {"slugs"}, "data/sorotan.toml", "", errors)
            slugs_val = sorotan_data.get("slugs")
            if not isinstance(slugs_val, list) or not all(isinstance(s, str) for s in slugs_val):
                errors.append(
                    ValidationError(
                        "data/sorotan.toml",
                        "slugs",
                        "Field slugs pada data/sorotan.toml harus berupa daftar string.",
                    )
                )
            else:
                seen_sorotan: set[str] = set()
                for s in slugs_val:
                    if not s.strip() or s != s.strip():
                        errors.append(
                            ValidationError(
                                "data/sorotan.toml",
                                "slugs",
                                "Entri slug pada data/sorotan.toml tidak boleh kosong atau mengandung spasi.",
                            )
                        )
                        continue
                    if s in seen_sorotan:
                        errors.append(
                            ValidationError(
                                "data/sorotan.toml",
                                "slugs",
                                f"Slug '{s}' duplikat pada data/sorotan.toml.",
                            )
                        )
                        continue
                    seen_sorotan.add(s)
                    if s not in seen_slugs:
                        errors.append(
                            ValidationError(
                                "data/sorotan.toml",
                                "slugs",
                                f"Slug '{s}' pada data/sorotan.toml tidak ditemukan di content/artikel/.",
                            )
                        )
                    elif s not in published_slugs:
                        errors.append(
                            ValidationError(
                                "data/sorotan.toml",
                                "slugs",
                                f"Artikel '{s}' pada data/sorotan.toml berstatus draf (draft = true) dan tidak boleh disorot.",
                            )
                        )
                if len(slugs_val) > sorotan_max_val:
                    errors.append(
                        ValidationError(
                            "data/sorotan.toml",
                            "slugs",
                            f"Jumlah sorotan ({len(slugs_val)}) melebihi batas maksimal extra.sorotan_max ({sorotan_max_val}).",
                        )
                    )

    # 5b. Validate agenda (content/agenda/*.md)
    agenda_dir = content_dir / "agenda"
    if agenda_dir.exists():
        for p in sorted(agenda_dir.iterdir()):
            if p.name == "_index.md" or p.suffix != ".md":
                continue
            rel = p.relative_to(root).as_posix()
            parsed = parse_toml_md(p, root, errors)
            if parsed is None:
                continue
            data, fm_raw, body = parsed
            check_no_pii(fm_raw, rel, "front_matter", errors)
            check_no_pii(body, rel, "body", errors)
            check_unknown_keys(data, {"title", "description", "slug", "extra"}, rel, "", errors)

            if not is_nonempty_str(data.get("title")):
                errors.append(ValidationError(rel, "title", "Judul agenda (title) wajib diisi."))
            if not is_nonempty_str(data.get("description")):
                errors.append(ValidationError(rel, "description", "Deskripsi agenda (description) wajib diisi."))

            ext = data.get("extra")
            if not isinstance(ext, dict):
                errors.append(ValidationError(rel, "extra", "Tabel [extra] wajib ada pada file agenda."))
                continue
            check_unknown_keys(ext, {"event_date", "event_time", "location", "fixture"}, rel, "extra", errors)
            if not is_valid_date(ext.get("event_date")):
                errors.append(
                    ValidationError(rel, "extra.event_date", "Field extra.event_date wajib berupa tanggal valid.")
                )
            if not is_nonempty_str(ext.get("event_time")):
                errors.append(ValidationError(rel, "extra.event_time", "Field extra.event_time wajib diisi."))
            if not is_nonempty_str(ext.get("location")):
                errors.append(ValidationError(rel, "extra.location", "Field extra.location wajib diisi."))
            if release and ext.get("fixture") is True:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.fixture",
                        "Konten uji (extra.fixture = true) tidak boleh ada saat rilis.",
                    )
                )

    # 6. Validate pengumuman (content/pengumuman/*.md)
    pengumuman_dir = content_dir / "pengumuman"
    if pengumuman_dir.exists():
        for p in sorted(pengumuman_dir.iterdir()):
            if p.name == "_index.md" or p.suffix != ".md":
                continue
            rel = p.relative_to(root).as_posix()
            parsed = parse_toml_md(p, root, errors)
            if parsed is None:
                continue
            data, fm_raw, body = parsed
            check_no_pii(fm_raw, rel, "front_matter", errors)
            check_no_pii(body, rel, "body", errors)
            check_unknown_keys(data, {"title", "description", "date", "slug", "extra"}, rel, "", errors)

            if not is_nonempty_str(data.get("title")):
                errors.append(ValidationError(rel, "title", "Judul pengumuman (title) wajib diisi."))
            if not is_nonempty_str(data.get("description")):
                errors.append(ValidationError(rel, "description", "Deskripsi pengumuman (description) wajib diisi."))
            if not is_valid_date(data.get("date")):
                errors.append(ValidationError(rel, "date", "Tanggal pengumuman (date) wajib berupa tanggal valid."))

            ext = data.get("extra")
            if not isinstance(ext, dict):
                errors.append(ValidationError(rel, "extra", "Tabel [extra] wajib ada pada file pengumuman."))
                continue
            check_unknown_keys(ext, {"pinned", "fixture"}, rel, "extra", errors)
            if not isinstance(ext.get("pinned"), bool):
                errors.append(
                    ValidationError(rel, "extra.pinned", "Field extra.pinned wajib ada dan berupa boolean.")
                )
            if release and ext.get("fixture") is True:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.fixture",
                        "Konten uji (extra.fixture = true) tidak boleh ada saat rilis.",
                    )
                )

    # 7. Check all remaining static/section markdown files for PII + placeholder/fixture flags
    known_dirs = {authors_dir, articles_dir, agenda_dir, pengumuman_dir}
    for md_file in sorted(content_dir.rglob("*.md")):
        if md_file.parent in known_dirs and md_file.name != "_index.md":
            continue
        if md_file.parent.parent == articles_dir and md_file.name == "index.md":
            continue
        rel = md_file.relative_to(root).as_posix()
        parsed = parse_toml_md(md_file, root, errors)
        if parsed is None:
            continue
        data, fm_raw, body = parsed
        check_no_pii(fm_raw, rel, "front_matter", errors)
        check_no_pii(body, rel, "body", errors)
        ext = data.get("extra", {})
        if isinstance(ext, dict):
            if release and ext.get("fixture") is True:
                errors.append(
                    ValidationError(rel, "extra.fixture", "Konten uji (extra.fixture = true) tidak boleh ada saat rilis.")
                )
            if release and ext.get("placeholder") is True:
                errors.append(
                    ValidationError(
                        rel,
                        "extra.placeholder",
                        "Halaman masih berstatus placeholder (extra.placeholder = true) dan belum diisi admin.",
                    )
                )

    # 8. Release-specific config checks
    if release:
        if "[GITHUB_OWNER]" in config_text:
            errors.append(
                ValidationError(
                    "config.toml",
                    "extra.github_owner",
                    "Placeholder '[GITHUB_OWNER]' di config.toml harus diganti dengan pemilik repositori GitHub.",
                )
            )
        admin_logins = extra_cfg.get("admin_logins", [])
        if not isinstance(admin_logins, list) or len(admin_logins) == 0:
            errors.append(
                ValidationError(
                    "config.toml",
                    "extra.admin_logins",
                    "Daftar extra.admin_logins di config.toml masih kosong; isi minimal satu username admin GitHub.",
                )
            )

    return errors


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Validasi konten HIPMMAST Media.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Direktori proyek/overlay yang divalidasi.")
    parser.add_argument("--release", action="store_true", help="Jalankan pemeriksaan ketat kesiapan rilis.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    errors = validate_repo(root, release=args.release)
    if errors:
        is_ci = bool(os.environ.get("GITHUB_ACTIONS"))
        for err in errors:
            if is_ci:
                print(err.format_github(), file=sys.stderr)
            print(err.format_human(), file=sys.stderr)
        print(f"Validasi gagal: ditemukan {len(errors)} kesalahan.", file=sys.stderr)
        return 1

    mode = "rilis" if args.release else "standar"
    print(f"Validasi {mode} berhasil: tidak ada kesalahan ditemukan di {root}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
