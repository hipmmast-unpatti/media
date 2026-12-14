# Frontend Contract — HIPMMAST Media

Dokumen ini mendefinisikan kontrak antara lapisan data/build (Zola, skrip Python, Sveltia CMS, CI) dengan lapisan presentasi (`templates/` dan `static/css/`). Desainer dapat mengganti `templates/` dan `static/css/` tanpa mengubah `content/`, `scripts/`, `config.toml`, atau workflow CI selama kontrak berikut dijaga.

## 1. Tabel URL (Dibangun dengan `get_url()`, kompatibel sub-path)

| Rute | Sumber Konten | Template |
| --- | --- | --- |
| `/` | `content/_index.md` + `artikel/_index.md` | `templates/index.html` |
| `/artikel/` & `/artikel/page/<n>/` | `content/artikel/_index.md` | `templates/artikel_list.html` |
| `/artikel/<slug>/` | `content/artikel/<slug>/index.md` | `templates/artikel.html` |
| `/kategori/` | Taksonomi `kategori` | `templates/kategori/list.html` |
| `/kategori/<slug>/` & `/kategori/<slug>/page/<n>/` | Taksonomi `kategori` (`paginate_by = 9`) | `templates/kategori/single.html` |
| `/penulis/` | `content/penulis/_index.md` | `templates/penulis_list.html` |
| `/penulis/<author_id>/` | `content/penulis/<author_id>.md` | `templates/penulis.html` |
| `/tersimpan/` | `content/tersimpan/_index.md` | `templates/tersimpan.html` |
| `/organisasi/` | `content/organisasi/_index.md` | `templates/organisasi.html` |
| `/organisasi/agenda/` | `content/organisasi/agenda.md` (sumber `agenda/_index.md`) | `templates/agenda_list.html` |
| `/organisasi/pengumuman/` | `content/organisasi/pengumuman.md` (sumber `pengumuman/_index.md`) | `templates/pengumuman_list.html` |
| `/organisasi/tentang/` | `content/organisasi/tentang.md` | `templates/tentang.html` |
| `/untuk-penulis/` | `content/untuk-penulis/_index.md` | `templates/untuk_penulis.html` |
| `/panduan-penulis/` | `content/panduan-penulis/_index.md` | `templates/panduan_penulis.html` |
| `/ruang-penulis/` | `content/ruang-penulis/_index.md` | `templates/ruang_penulis.html` |
| `/admin/` | `static/admin/index.html` (noindex, di luar Zola) | Sveltia CMS pemilik |
| `/tulis/<author_id>/` | `static/tulis/<author_id>/` (dihasilkan `gen_admin_config.py`, noindex) | Sveltia CMS per penulis |
| `/404.html` | Halaman error bawaan Zola | `templates/404.html` |

## 2. Data & Variabel per Template

- **Global (`config`) & aset default**: `config.title`, `config.description`, `config.base_url`, `config.extra.site_name`, `config.extra.site_tagline`, `config.extra.kategori` (`[{slug, nama}]`), `config.extra.github_owner`, `config.extra.github_repo`, `config.extra.paginate_by`, `config.extra.instagram`, `config.extra.tiktok`, `config.extra.facebook_name`, `config.extra.facebook_url`, `config.extra.sekretariat`. `base.html` menautkan `static/favicon.svg` dan memakai `static/og-default.png` (URL absolut via `get_url`) untuk `og:image` dan `twitter:image` bila halaman tidak memiliki `extra.cover`.
- **`index.html`**: Mengambil `artikel/_index.md` via `get_section`, `penulis/_index.md` via `get_section`, `get_taxonomy(kind="kategori", required=false)`, dan `data/sorotan.toml` via `load_data`. Urutan *Sorotan* mengikuti `slugs` (maks `extra.sorotan_max`) dan menampilkan *Terbaru*. Menyematkan `#article-index` JSON hanya jika ada artikel atau untuk carousel tersimpan.
- **`artikel.html`**: `page.title`, `page.description`, `page.date`, `page.reading_time`, `page.taxonomies.kategori`, `page.extra.author_id`, `page.extra.cover`, `page.extra.cover_alt`, `page.content`, dan status sorotan dari `data/sorotan.toml`. Mengambil data penulis via `get_section(path="penulis/_index.md")`.
- **`kategori/list.html` & `kategori/single.html`**: `terms` / `term` + `paginator`. Memakai `config.extra.kategori` sebagai sumber urutan & label kategori.
- **`penulis.html`**: `page.title`, `page.extra.*` (`author_id`, `foto`, `bidang`, `jabatan`, `angkatan`, `role`, `bio`, `instagram`, `tiktok`). Menghitung artikel milik `author_id` dari `get_section(path="artikel/_index.md")`: jumlah artikel, daftar kategori unik, tanggal terakhir menulis, dan artikel yang ada di `data/sorotan.toml`.
- **`agenda_list.html`**: Mengambil `agenda/_index.md`, membandingkan `extra.event_date` dengan tanggal hari ini (`now() | date(format="%Y-%m-%d")`, konteks WIT via rebuild harian 00:00 WIT) untuk memisah *Akan datang* vs *Sudah lewat*.
- **`pengumuman_list.html`**: Mengambil `pengumuman/_index.md`, mengurutkan `extra.pinned == true` lebih dahulu.
- **`tentang.html`**: Memeriksa `page.extra.placeholder == true`; jika benar, merender `"Halaman ini sedang disiapkan oleh admin."`.
- **`ruang_penulis.html`**: Merender tab `#mulai`, `#tulisanku`, `#ide` sebagai seksi halaman yang dapat diakses tanpa JS; menyematkan JSON daftar penulis (`#author-list`), konfigurasi URL (`#space-config`: `tulisUrl`, `issueUrl`), dan `#article-index` untuk fitur interaktif JS (`static/js/author-space.js`). Tautan editor memakai `/tulis/<author_id>/` pilihan pengguna; jika belum ada pilihan, pemilih nama ditampilkan lebih dahulu.
- **`panduan_penulis.html`**: Checklist interaktif (`static/js/checklist.js`) dengan tombol salin sintaks Markdown yang disembunyikan secara bawaan.
- **`tersimpan.html`**: Menyematkan `#article-index` JSON + state kosong tanpa JS/localStorage; daftar tersimpan dirender oleh `static/js/saved.js`.

## 3. Kunci `localStorage`, Modul JS & Skema JSON Indeks

Semua akses `localStorage` wajib dibungkus `try/catch` dan fitur interaktif disembunyikan secara bawaan bila JS/storage tidak tersedia. Modul ES vanilla (`defer`/module) di `static/js/`: `bookmarks.js`, `saved.js`, `share.js`, `progress.js`, `author-space.js`, `checklist.js`.

- **`hm.bookmarks.v1`**: Array JSON berisi slug artikel (`["artikel-satu", "artikel-dua"]`).
- **`hm.author.v1`**: String `author_id` yang dipilih di `/ruang-penulis/` (mis. `"2000101"` atau `"redaksi"`).
- **`hm.starter.v1`**: Array JSON berisi id langkah checklist yang sudah dicentang di tab *Mulai* (`/ruang-penulis/`).
- **`hm.guide-checklist.v1`**: Array JSON berisi id langkah checklist yang sudah dicentang di `/panduan-penulis/`.

**Skema `<script type="application/json" id="article-index">`:**
Array objek dengan field:
```json
[
  {
    "slug": "kebab-case",
    "title": "Judul Artikel",
    "description": "Ringkasan singkat",
    "url": "https://.../artikel/kebab-case/",
    "date": "2026-12-13",
    "date_label": "13 Des 2026",
    "kategori": "kampus",
    "kategori_nama": "Kampus",
    "author_id": "2000101",
    "author_name": "Nama Penulis",
    "minutes": 5,
    "highlighted": false,
    "cover": "https://.../artikel/kebab-case/cover.webp",
    "cover_alt": "Alt sampul"
  }
]
```

## 4. Fitur yang Sengaja Tidak Ada (Dilarang)

Sesuai arsitektur statis murni: tidak ada like/reaksi, penghitung view, popularitas berdasar view, komentar, akun pembaca, form pengirim data, backend newsletter, pencarian server, analitik/pelacak, widget pihak ketiga, atau `fetch`/`XHR` pada halaman publik. Tidak ada `innerHTML` dari data tersimpan/indeks (hanya `createElement` + `textContent`).
