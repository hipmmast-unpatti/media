#!/usr/bin/env python3
"""Generate owner (/admin/) and per-author (/tulis/<id>/) Sveltia CMS configs.

Both entry points share the same self-hosted Sveltia bundle under static/admin/.
The generated config files and author pages are git-ignored; run this script via
`make admin-config`, `make build`, or `make check`.
"""

from __future__ import annotations

import argparse
import html
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GENERATED_MARKER = ".generated-by-gen-admin-config"


def yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def load_config(root: Path) -> dict:
    return tomllib.loads((root / "config.toml").read_text(encoding="utf-8"))


def split_front_matter(text: str) -> dict:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "+++":
        return {}
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "+++":
            try:
                return tomllib.loads("".join(lines[1:idx]))
            except tomllib.TOMLDecodeError:
                return {}
    return {}


def collect_authors(root: Path) -> list[dict]:
    authors: list[dict] = []
    penulis_dir = root / "content" / "penulis"
    if not penulis_dir.exists():
        return authors
    for path in sorted(penulis_dir.glob("*.md")):
        data = split_front_matter(path.read_text(encoding="utf-8"))
        extra = data.get("extra")
        if not isinstance(extra, dict):
            continue
        author_id = extra.get("author_id", path.stem)
        role = extra.get("role", "")
        if not isinstance(author_id, str) or not author_id:
            continue
        authors.append(
            {
                "author_id": author_id,
                "title": str(data.get("title", author_id)),
                "role": str(role),
                "github_login": str(extra.get("github_login", "")),
            }
        )
    return authors


def category_options_block(categories: list[dict]) -> str:
    lines = []
    for cat in categories:
        slug = str(cat.get("slug", ""))
        nama = str(cat.get("nama", slug))
        lines.append(f"              - {{ label: {yaml_quote(nama)}, value: {yaml_quote(slug)} }}")
    return "\n".join(lines)


def backend_block(extra: dict) -> str:
    owner = str(extra.get("github_owner", "[GITHUB_OWNER]")).strip()
    repo = str(extra.get("github_repo", "hipmmast-media")).strip()
    branch = str(extra.get("branch", "main")).strip()
    return f"""backend:
  name: github
  repo: {yaml_quote(f"{owner}/{repo}")}
  branch: {yaml_quote(branch)}
  auth_methods:
    - token
"""


def media_and_slug_block() -> str:
    return """media_folder: static/uploads
public_folder: /uploads

media_libraries:
  default:
    config:
      max_file_size: 512000
      slugify_filename: true
      transformations:
        raster_image:
          format: webp
          quality: 85
          width: 1600
          height: 1600
  stock_assets:
    providers: []

slug:
  encoding: ascii
  clean_accents: true
  sanitize_replacement: "-"
  lowercase: true
"""


def article_fields_block(cat_options: str, *, author_id: str | None, readonly: bool) -> str:
    ro = "true" if readonly else "false"
    if author_id is None:
        author_field = """          - label: "Penulis"
            name: author_id
            widget: relation
            collection: penulis
            value_field: "extra.author_id"
            search_fields:
              - title
              - "extra.author_id"
              - "extra.bidang"
            display_fields:
              - title
              - "extra.bidang"
            default: "redaksi"
            required: true
            readonly: true"""
    else:
        author_field = f"""          - label: "Penulis"
            name: author_id
            widget: string
            default: {yaml_quote(author_id)}
            required: true
            readonly: true
            hint: "Terikat otomatis ke identitas halaman ini dan tidak dapat diubah."
"""

    return f"""      - label: "Judul artikel"
        name: title
        widget: string
        required: true
        readonly: {ro}
        hint: "Judul jelas dan informatif untuk pembaca."
      - label: "Ringkasan singkat"
        name: description
        widget: text
        required: true
        maxlength: 200
        readonly: {ro}
        hint: "Maksimal 200 karakter (1-2 kalimat ringkas untuk kartu artikel)."
      - label: "Tanggal terbit"
        name: date
        widget: datetime
        type: date
        required: true
        readonly: {ro}
      - label: "Slug URL (permanen)"
        name: slug
        widget: string
        required: true
        readonly: {ro}
        pattern:
          - "^[a-z0-9]+(-[a-z0-9]+)*$"
          - "Gunakan huruf kecil, angka, dan tanda hubung (kebab-case)."
        hint: "Harus sama dengan nama folder artikel dan tidak boleh diubah setelah terbit."
      - label: "Tarik dari publik"
        name: draft
        widget: boolean
        default: false
        required: false
        readonly: {ro}
        hint: "Aktifkan untuk menyembunyikan artikel terbit sementara tanpa menghapus riwayat."
      - label: "Taksonomi"
        name: taxonomies
        widget: object
        required: true
        readonly: {ro}
        fields:
          - label: "Kategori"
            name: kategori
            widget: select
            multiple: true
            min: 1
            max: 1
            required: true
            readonly: {ro}
            hint: "Pilih tepat satu kategori."
            options:
{cat_options}
      - label: "Metadata artikel"
        name: extra
        widget: object
        required: true
        readonly: {ro}
        fields:
{author_field}
          - label: "Foto sampul"
            name: cover
            widget: image
            required: true
            readonly: {ro}
            hint: "Lanskap 16:9, maksimal 500 KB (otomatis dikonversi ke WebP bila didukung browser)."
          - label: "Teks alternatif sampul (alt)"
            name: cover_alt
            widget: string
            required: true
            readonly: {ro}
            hint: "Jelaskan isi foto sampul untuk aksesibilitas pembaca."
      - label: "Isi artikel"
        name: body
        widget: markdown
        required: true
        readonly: {ro}
"""


def owner_config(cfg: dict) -> str:
    extra = cfg.get("extra", {})
    site_name = str(extra.get("site_name", "HIPMMAST Media")).strip()
    base_url = str(cfg.get("base_url", "")).rstrip("/")
    categories = extra.get("kategori", [])
    if not isinstance(categories, list):
        categories = []
    sorotan_max = extra.get("sorotan_max", 5)
    if isinstance(sorotan_max, bool) or not isinstance(sorotan_max, int) or sorotan_max < 1:
        sorotan_max = 5
    cat_options = category_options_block(categories)

    return f"""# Dihasilkan otomatis oleh scripts/gen_admin_config.py dari config.toml.
# Jangan sunting file ini secara langsung; ubah config.toml lalu jalankan `make admin-config`.
# Halaman PEMILIK: koleksi non-artikel memakai publish_mode simple (commit langsung);
# koleksi artikel hanya untuk melihat/menghapus dan memakai editorial_workflow.

{backend_block(extra)}
publish_mode: simple
site_url: {yaml_quote(base_url)}
display_url: "./"

{media_and_slug_block()}
collections:
  - name: artikel
    label: "Artikel"
    label_singular: "Artikel"
    folder: content/artikel
    create: false
    delete: true
    duplicate: false
    format: toml-frontmatter
    extension: md
    path: "{{{{slug}}}}/index"
    media_folder: ""
    public_folder: ""
    slug: "{{{{slug}}}}"
    publish_mode: editorial_workflow
    summary: "{{{{title}}}} — {{{{date}}}}"
    fields:
{article_fields_block(cat_options, author_id=None, readonly=True)}

  - name: penulis
    label: "Penulis"
    label_singular: "Penulis"
    folder: content/penulis
    create: true
    publish_mode: simple
    format: toml-frontmatter
    extension: md
    slug: "{{{{extra.author_id}}}}"
    summary: "{{{{title}}}} ({{{{extra.author_id}}}})"
    fields:
      - label: "Nama tampilan"
        name: title
        widget: string
        required: true
      - label: "Slug"
        name: slug
        widget: string
        required: true
        hint: "Isi sama dengan ID penulis (contoh: 2000101 atau redaksi)."
      - label: "Data penulis"
        name: extra
        widget: object
        required: true
        fields:
          - label: "ID Penulis"
            name: author_id
            widget: string
            required: true
            pattern:
              - "^(redaksi|20[0-9]{{2}}[1-9](0[1-9]|[1-9][0-9]))$"
              - "Format 7 digit: tahun (4 digit) + angkatan ke- (1-9) + nomor urut (01-99), contoh 2000101. Atau: redaksi."
          - label: "Foto"
            name: foto
            widget: image
            required: false
            choose_url: false
            media_folder: "/static/img/penulis"
            public_folder: "/img/penulis"
            hint: "Opsional, hanya atas persetujuan penulis. Rasio persegi, JPG/WebP, kecil (disarankan di bawah 300 KB)."
          - label: "Bidang"
            name: bidang
            widget: string
            required: false
            hint: "Wajib untuk anggota; tulis persis nama bidang resmi. Boleh kosong untuk redaksi."
          - label: "Jabatan"
            name: jabatan
            widget: select
            required: false
            options:
              - Ketua Umum
              - Sekretaris Umum
              - Bendahara Umum
              - Wakil Bendahara Umum
              - Ketua Bidang
              - Sekretaris Bidang
              - Anggota Bidang
              - Anggota
          - label: "Angkatan"
            name: angkatan
            widget: number
            value_type: int
            min: 2000
            max: 2100
            required: true
          - label: "Peran"
            name: role
            widget: select
            required: true
            default: "author"
            options:
              - author
              - admin
              - super_admin
              - redaksi
          - label: "Username GitHub"
            name: github_login
            widget: string
            required: false
            pattern:
              - "^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){{0,38}}$"
              - "Gunakan username GitHub yang valid (huruf, angka, atau tanda hubung tunggal)."
            hint: "Wajib untuk peran author atau admin; tidak wajib untuk redaksi. Harus unik (tidak peka huruf besar/kecil)."
          - label: "Bio singkat"
            name: bio
            widget: text
            required: false
            maxlength: 160
            hint: "Opsional, maksimal 160 karakter, hanya atas persetujuan penulis. Jangan tulis email/nomor HP."
          - label: "Instagram (tanpa @)"
            name: instagram
            widget: string
            required: false
            hint: "Opsional. Isi username saja tanpa tanda @ atau URL."
          - label: "TikTok (tanpa @)"
            name: tiktok
            widget: string
            required: false
            hint: "Opsional. Isi username saja tanpa tanda @ atau URL."
          - label: "ID Anggota"
            name: anggota_id
            widget: hidden
            default: ""
            required: false

  - name: agenda
    label: "Agenda"
    label_singular: "Agenda"
    folder: content/agenda
    create: true
    publish_mode: simple
    format: toml-frontmatter
    extension: md
    slug: "{{{{slug}}}}"
    summary: "{{{{title}}}} — {{{{extra.event_date}}}}"
    fields:
      - label: "Nama kegiatan"
        name: title
        widget: string
        required: true
      - label: "Ringkasan kegiatan"
        name: description
        widget: text
        required: true
        maxlength: 200
      - label: "Detail agenda"
        name: extra
        widget: object
        required: true
        fields:
          - label: "Tanggal kegiatan"
            name: event_date
            widget: datetime
            type: date
            required: true
          - label: "Waktu (WIT)"
            name: event_time
            widget: string
            required: true
            hint: "Contoh: 15:30 WIT"
          - label: "Lokasi"
            name: location
            widget: string
            required: true
      - label: "Catatan tambahan"
        name: body
        widget: markdown
        required: false

  - name: pengumuman
    label: "Pengumuman"
    label_singular: "Pengumuman"
    folder: content/pengumuman
    create: true
    publish_mode: simple
    format: toml-frontmatter
    extension: md
    slug: "{{{{slug}}}}"
    summary: "{{{{title}}}} — {{{{date}}}}"
    fields:
      - label: "Judul pengumuman"
        name: title
        widget: string
        required: true
      - label: "Isi ringkas"
        name: description
        widget: text
        required: true
        maxlength: 240
      - label: "Tanggal pengumuman"
        name: date
        widget: datetime
        type: date
        required: true
      - label: "Pengaturan"
        name: extra
        widget: object
        required: true
        fields:
          - label: "Sematkan di atas"
            name: pinned
            widget: boolean
            default: false
            required: false
      - label: "Detail pengumuman"
        name: body
        widget: markdown
        required: false

  - name: halaman
    label: "Halaman"
    publish_mode: simple
    files:
      - name: tentang
        label: "Tentang Organisasi"
        file: content/organisasi/tentang.md
        format: toml-frontmatter
        fields:
          - {{ label: "Judul", name: title, widget: string, required: true }}
          - {{ label: "Deskripsi", name: description, widget: text, required: true }}
          - {{ label: "Template", name: template, widget: hidden, default: "tentang.html" }}
          - label: "Pengaturan"
            name: extra
            widget: object
            required: true
            fields:
              - label: "Status draf placeholder"
                name: placeholder
                widget: boolean
                default: false
                hint: "Matikan (false) setelah teks resmi Tentang HIPMMAST diisi."
          - {{ label: "Isi halaman", name: body, widget: markdown, required: true }}

      - name: panduan-penulis
        label: "Panduan Penulis"
        file: content/panduan-penulis/_index.md
        format: toml-frontmatter
        fields:
          - {{ label: "Judul", name: title, widget: string, required: true }}
          - {{ label: "Deskripsi", name: description, widget: text, required: true }}
          - {{ label: "Template", name: template, widget: hidden, default: "panduan_penulis.html" }}
          - {{ label: "Catatan tambahan", name: body, widget: markdown, required: false }}

      - name: untuk-penulis
        label: "Untuk Penulis"
        file: content/untuk-penulis/_index.md
        format: toml-frontmatter
        fields:
          - {{ label: "Judul", name: title, widget: string, required: true }}
          - {{ label: "Deskripsi", name: description, widget: text, required: true }}
          - {{ label: "Template", name: template, widget: hidden, default: "untuk_penulis.html" }}
          - {{ label: "Catatan tambahan", name: body, widget: markdown, required: false }}

  - name: sorotan
    label: "Sorotan"
    label_singular: "Sorotan"
    publish_mode: simple
    files:
      - name: sorotan
        label: "Sorotan beranda"
        file: data/sorotan.toml
        format: toml
        fields:
          - label: "Daftar artikel sorotan (urut)"
            name: slugs
            widget: list
            required: false
            max: {sorotan_max}
            allow_reorder: true
            hint: "Maksimal {sorotan_max} artikel terbit. Urutan menentukan tampilan di beranda."
            field:
              label: "Artikel"
              name: slug
              widget: relation
              collection: artikel
              value_field: "slug"
              search_fields: ["title", "slug"]
              display_fields: ["title", "slug"]
"""


def author_config(cfg: dict, author: dict) -> str:
    extra = cfg.get("extra", {})
    base_url = str(cfg.get("base_url", "")).rstrip("/")
    categories = extra.get("kategori", [])
    if not isinstance(categories, list):
        categories = []
    cat_options = category_options_block(categories)
    author_id = author["author_id"]
    author_name = author["title"]

    return f"""# Dihasilkan otomatis oleh scripts/gen_admin_config.py untuk {author_id}.
# Halaman PENULIS: hanya koleksi artikel milik sendiri, tanpa akses koleksi lain.
# Jangan sunting file ini secara langsung; ubah config.toml/content/penulis lalu
# jalankan `make admin-config`.

{backend_block(extra)}
publish_mode: editorial_workflow
site_url: {yaml_quote(base_url)}
display_url: "./"

{media_and_slug_block()}
collections:
  - name: artikel
    label: "Artikel saya"
    label_singular: "Artikel"
    folder: content/artikel
    create: true
    delete: false
    duplicate: false
    format: toml-frontmatter
    extension: md
    path: "{{{{slug}}}}/index"
    media_folder: ""
    public_folder: ""
    slug: "{{{{slug}}}}"
    publish_mode:
      type: editorial_workflow
      allow_incomplete_drafts: false
    filter:
      field: "extra.author_id"
      value: {yaml_quote(author_id)}
    summary: "{{{{title}}}} — {{{{date}}}}"
    fields:
{article_fields_block(cat_options, author_id=author_id, readonly=False)}
"""


def author_page_html(template: str, author: dict, site_name: str) -> str:
    replacements = {
        "__AUTHOR_ID__": html.escape(author["author_id"], quote=True),
        "__AUTHOR_NAME__": html.escape(author["title"], quote=True),
        "__SITE_NAME__": html.escape(site_name, quote=True),
    }
    result = template
    for key, value in replacements.items():
        result = result.replace(key, value)
    return result


def write_owner_config(root: Path, cfg: dict) -> Path:
    path = root / "static" / "admin" / "config.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(owner_config(cfg), encoding="utf-8")
    return path


def write_author_pages(root: Path, cfg: dict, authors: list[dict]) -> list[Path]:
    tulis_dir = root / "static" / "tulis"
    tulis_dir.mkdir(parents=True, exist_ok=True)
    template_path = tulis_dir / "template.html"
    if not template_path.exists():
        raise FileNotFoundError(f"Template halaman penulis tidak ditemukan: {template_path}")
    template = template_path.read_text(encoding="utf-8")
    site_name = str(cfg.get("extra", {}).get("site_name", "HIPMMAST Media"))

    # Remove only directories generated by this script; keep tracked static files.
    for child in tulis_dir.iterdir():
        if child.is_dir() and (child / GENERATED_MARKER).exists():
            shutil.rmtree(child)

    written: list[Path] = []
    for author in authors:
        if author["role"] != "author":
            continue
        author_dir = tulis_dir / author["author_id"]
        author_dir.mkdir(parents=True, exist_ok=True)
        (author_dir / GENERATED_MARKER).write_text("generated\n", encoding="utf-8")
        (author_dir / "index.html").write_text(
            author_page_html(template, author, site_name), encoding="utf-8"
        )
        (author_dir / "config.yml").write_text(author_config(cfg, author), encoding="utf-8")
        written.append(author_dir)
    return written


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Generate konfigurasi CMS pemilik dan halaman penulis.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Direktori proyek/overlay.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    config_path = root / "config.toml"
    if not config_path.exists():
        print(f"Error: {config_path} tidak ditemukan.", file=sys.stderr)
        return 1

    cfg = load_config(root)
    authors = collect_authors(root)

    admin_path = write_owner_config(root, cfg)
    author_dirs = write_author_pages(root, cfg, authors)

    print(f"Generated {admin_path}")
    for author_dir in author_dirs:
        print(f"Generated {author_dir}")
    if not author_dirs:
        print("Tidak ada penulis ber-peran 'author'; hanya config pemilik yang dibuat.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
