# Model Konten — HIPMMAST Media

Sumber tunggal daftar kategori berada di `config.toml` pada `[[extra.kategori]]`:
`berita`, `kampus`, `budaya`, `beasiswa`, `opini`.

## 1. Artikel (`content/artikel/<slug>/index.md`)

Setiap artikel berupa *page bundle* dalam foldernya sendiri. Semua gambar artikel diletakkan di folder yang sama (`<= 500 KB`, format `webp`, `jpg`, `jpeg`, `png`, atau `avif`).

```toml
+++
title = "Judul Artikel"
description = "Ringkasan maksimal 200 karakter."
date = 2026-12-01
slug = "judul-artikel"        # Harus sama dengan nama folder, kebab-case, permanen setelah terbit
draft = false                 # true = ditarik sementara ("Tarik dari publik")

[taxonomies]
kategori = ["kampus"]         # Tepat satu kategori dari config.toml

[extra]
author_id = "2000101"         # Harus ada di content/penulis/
cover = "cover.webp"          # File di folder yang sama
cover_alt = "Deskripsi foto"  # Wajib diisi
+++
```

Sorotan beranda **tidak** disimpan di front matter artikel. Daftar terurutnya berada di `data/sorotan.toml` (lihat bagian 7).

## 2. Penulis (`content/penulis/<author_id>.md`)

ID penulis mengikuti pola 7 digit: tahun (4 digit) + angkatan ke- (1–9) + nomor urut (01–99), mis. `2000101`, atau `redaksi` untuk akun editorial bersama (`content/penulis/redaksi.md`).

```toml
+++
title = "Nama Tampilan"
slug = "2000101"

[extra]
author_id = "2000101"
foto = "/img/penulis/nama.webp" # Opsional, file di static/img/penulis/
bidang = "Nama Bidang"          # Wajib untuk anggota; boleh kosong untuk redaksi
jabatan = "Anggota"             # Wajib untuk anggota; salah satu dari 8 jabatan resmi
angkatan = 2023               # Integer (2000 .. tahun sekarang + 1)
role = "author"               # author | admin | super_admin | redaksi
github_login = "username"     # Wajib untuk author/admin; unik tanpa beda huruf besar/kecil
bio = ""                      # Opsional, <= 160 karakter, hanya dengan persetujuan
instagram = ""                # Opsional, username polos tanpa @ atau URL
tiktok = ""                   # Opsional, username polos tanpa @ atau URL
anggota_id = ""               # Dicadangkan untuk database organisasi mendatang
+++
```

Nilai `jabatan` yang sah: `Ketua Umum`, `Sekretaris Umum`, `Bendahara Umum`, `Wakil Bendahara Umum`, `Ketua Bidang`, `Sekretaris Bidang`, `Anggota Bidang`, `Anggota`. Foto penulis memakai folder global `static/img/penulis/` dan dirujuk sebagai `/img/penulis/<file>`, berbeda dari cover artikel yang berada di folder page bundle masing-masing.

## 3. Agenda (`content/agenda/<slug>.md`)

Status *Akan datang* vs *Sudah lewat* dihitung pada saat **build** menggunakan zona waktu kontekstual Ambon (WIT, UTC+9).

```toml
+++
title = "Nama Kegiatan"
description = "Ringkasan kegiatan."

[extra]
event_date = 2026-12-20
event_time = "15:00 WIT"
location = "Lokasi Kegiatan"
+++
```

## 4. Pengumuman (`content/pengumuman/<slug>.md`)

```toml
+++
title = "Judul Pengumuman"
description = "Ringkasan pengumuman."
date = 2026-12-10

[extra]
pinned = false
+++
```

## 5. Halaman Statis

- `content/_index.md` — Beranda (`/`)
- `content/organisasi/_index.md` — Beranda Organisasi (`/organisasi/`)
- `content/organisasi/agenda.md` — Daftar Agenda (`/organisasi/agenda/`, membaca `agenda/_index.md`)
- `content/organisasi/pengumuman.md` — Daftar Pengumuman (`/organisasi/pengumuman/`, membaca `pengumuman/_index.md`)
- `content/organisasi/tentang.md` — Profil Organisasi (`/organisasi/tentang/`; membawa `extra.placeholder = true` hingga diisi admin)
- `content/panduan-penulis/_index.md` — Panduan Penulis (`/panduan-penulis/`)
- `content/untuk-penulis/_index.md` — Untuk Penulis (`/untuk-penulis/`)
- `content/ruang-penulis/_index.md` — Ruang Penulis (`/ruang-penulis/`)
- `content/tersimpan/_index.md` — Artikel Tersimpan (`/tersimpan/`)

## 6. Aturan Privasi Global

- Alamat email, nomor telepon, alamat rumah, dan token/rahasia **dilarang** di seluruh `content/` (front matter dan isi author/agenda/pengumuman/halaman statis).
- Ukuran setiap file di `content/` maksimal **1 MB**; gambar di folder artikel maksimal **500 KB**.

## 7. Sorotan Beranda (`data/sorotan.toml`)

Daftar artikel sorotan disimpan terurut di luar `content/`, sehingga penulis non-admin tidak dapat mengubahnya lewat PR artikel:

```toml
slugs = ["judul-artikel-satu", "judul-artikel-dua"]
```

- Maksimal entri mengikuti `config.toml` → `extra.sorotan_max` (bawaan `5`).
- Setiap slug harus ada di `content/artikel/`, unik, dan artikelnya bukan draf.
- Hanya dapat disunting pemilik/admin lewat koleksi file **Sorotan** di `/admin/`.
- Template dan `#article-index` menurunkan status sorotan dari daftar ini (field JSON `highlighted`), bukan dari `extra.editor_pick`.
