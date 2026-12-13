#!/usr/bin/env python3
"""Generate static/admin/config.yml from config.toml [extra]."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_TOML = ROOT / "config.toml"
ADMIN_CONFIG_YML = ROOT / "static" / "admin" / "config.yml"


def yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_config_yml(cfg: dict) -> str:
    extra = cfg.get("extra", {})
    owner = str(extra.get("github_owner", "[GITHUB_OWNER]")).strip()
    repo = str(extra.get("github_repo", "hipmmast-media")).strip()
    branch = str(extra.get("branch", "main")).strip()
    site_name = str(extra.get("site_name", "HIPMMAST Media")).strip()
    categories = extra.get("kategori", [])

    cat_options_lines = []
    for cat in categories:
        slug = str(cat["slug"])
        nama = str(cat["nama"])
        cat_options_lines.append(
            f"              - {{ label: {yaml_quote(nama)}, value: {yaml_quote(slug)} }}"
        )
    cat_options_block = "\n".join(cat_options_lines)

    return f"""# Dihasilkan otomatis oleh scripts/gen_admin_config.py dari config.toml.
# Jangan sunting file ini secara langsung; ubah config.toml lalu jalankan `make admin-config`.

backend:
  name: github
  repo: {yaml_quote(f"{owner}/{repo}")}
  branch: {yaml_quote(branch)}
  auth_methods:
    - token

publish_mode: editorial_workflow
site_url: "https://hipmmast-unpatti.github.io/media"
display_url: "./"

# Media bawaan untuk unggahan non-bundle; koleksi artikel memakai folder per entri (media_folder: "").
media_folder: static/uploads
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

collections:
  - name: artikel
    label: "Artikel"
    label_singular: "Artikel"
    folder: content/artikel
    create: true
    format: toml-frontmatter
    extension: md
    path: "{{{{slug}}}}/index"
    media_folder: ""
    public_folder: ""
    slug: "{{{{slug}}}}"
    summary: "{{{{title}}}} — {{{{date}}}}"
    fields:
      - label: "Judul artikel"
        name: title
        widget: string
        required: true
        hint: "Judul jelas dan informatif untuk pembaca {site_name}."
      - label: "Ringkasan singkat"
        name: description
        widget: text
        required: true
        maxlength: 200
        hint: "Maksimal 200 karakter (1-2 kalimat ringkas untuk kartu artikel)."
      - label: "Tanggal terbit"
        name: date
        widget: datetime
        type: date
        required: true
      - label: "Slug URL (permanen)"
        name: slug
        widget: string
        required: true
        pattern:
          - "^[a-z0-9]+(-[a-z0-9]+)*$"
          - "Gunakan huruf kecil, angka, dan tanda hubung (kebab-case), contoh: aksi-bersih-pantai"
        hint: "Harus sama dengan nama folder artikel dan tidak boleh diubah setelah terbit."
      - label: "Tarik dari publik"
        name: draft
        widget: boolean
        default: false
        required: false
        hint: "Aktifkan untuk menyembunyikan artikel terbit sementara waktu tanpa menghapus riwayat."
      - label: "Taksonomi"
        name: taxonomies
        widget: object
        required: true
        fields:
          - label: "Kategori"
            name: kategori
            widget: select
            multiple: true
            min: 1
            max: 1
            required: true
            hint: "Pilih tepat satu kategori."
            options:
{cat_options_block}
      - label: "Metadata artikel"
        name: extra
        widget: object
        required: true
        fields:
          - label: "Penulis"
            name: author_id
            widget: relation
            collection: penulis
            value_field: "extra.author_id"
            search_fields:
              - title
              - "extra.author_id"
              - "extra.divisi"
            display_fields:
              - title
              - "extra.divisi"
            default: "redaksi"
            required: true
          - label: "Foto sampul"
            name: cover
            widget: image
            required: true
            hint: "Lanskap 16:9, maksimal 500 KB (otomatis dikonversi ke WebP bila didukung browser)."
          - label: "Teks alternatif sampul (alt)"
            name: cover_alt
            widget: string
            required: true
            hint: "Jelaskan isi foto sampul untuk aksesibilitas pembaca."
          - label: "Pilihan editor"
            name: editor_pick
            widget: boolean
            default: false
            required: false
            hint: "Hanya admin. Divalidasi otomatis oleh CI pada Pull Request."
      - label: "Isi artikel"
        name: body
        widget: markdown
        required: true

  - name: penulis
    label: "Penulis"
    label_singular: "Penulis"
    folder: content/penulis
    create: true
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
        hint: "Isi sama dengan ID penulis (contoh: a-0001 atau redaksi)."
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
              - "^(redaksi|a-[0-9]{{4}})$"
              - "Gunakan format a-0001 (4 digit) atau redaksi."
          - label: "Divisi"
            name: divisi
            widget: string
            required: true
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
"""


def main() -> int:
    if not CONFIG_TOML.exists():
        print(f"Error: {CONFIG_TOML} tidak ditemukan.", file=sys.stderr)
        return 1
    cfg = tomllib.loads(CONFIG_TOML.read_text(encoding="utf-8"))
    ADMIN_CONFIG_YML.parent.mkdir(parents=True, exist_ok=True)
    ADMIN_CONFIG_YML.write_text(build_config_yml(cfg), encoding="utf-8")
    print(f"Generated {ADMIN_CONFIG_YML}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
