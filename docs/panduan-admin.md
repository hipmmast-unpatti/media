# Panduan Admin — HIPMMAST Media

Panduan operasional untuk admin redaksi dan pemilik organisasi (`@[GITHUB_OWNER]`).

## 1. Peran, Halaman CMS, dan Tanggung Jawab

- **Pemilik / Super Admin**: Pemilik GitHub Organization `[GITHUB_OWNER]`. Mengatur proteksi branch `main`, daftar bypass ruleset (hanya pemilik), kebijakan Fine-Grained Token, keanggotaan kolaborator, dan halaman GitHub Pages.
- **Admin**: Kolaborator dengan akses **Write** dan username GitHub-nya tercatat di `config.toml` → `extra.admin_logins`. Admin boleh mengubah file apa pun lewat PR, tetapi tetap melewati `scripts/validate.py`.
- **Penulis**: Kolaborator dengan akses **Write** tanpa hak merge ke `main`. Penulis memakai halaman `/tulis/<author_id>/`, bukan `/admin/`.

Dua halaman CMS dipisahkan:

| Halaman | Untuk siapa | Isi |
| --- | --- | --- |
| `/admin/` | Pemilik/admin | Artikel (lihat/hapus saja), Penulis, Agenda, Pengumuman, Halaman, dan **Sorotan** |
| `/tulis/<author_id>/` | Satu penulis ber-peran `author` | Hanya artikel milik penulis itu; `author_id` terkunci |

Halaman `/admin/` tidak ditautkan dari halaman publik mana pun. Halaman `/tulis/<author_id>/` dibuat otomatis oleh `scripts/gen_admin_config.py` dari `content/penulis/` dan tidak diindeks mesin pencari.

## 2. Meninjau & Menerbitkan Artikel (Pull Request)

1. Buka tab **Pull Requests** pada repositori `[GITHUB_OWNER]/hipmmast-media` di GitHub.
2. Pastikan pemeriksaan otomatis **`validate`** berwarna hijau (lolos `validate.py`, unit test, `check_pr_rules.py`, `check_no_prototype.py`, dan build Zola).
3. Tinjau isi tulisan, foto sampul, `cover_alt`, dan pastikan tidak ada data pribadi (email/HP).
4. Jika perlu perbaikan, pilih **Request changes** pada tinjauan PR dan tulis catatan yang jelas untuk penulis. Status ini setara dengan **"Perlu revisi"**.
5. Jika sudah layak terbit, klik **Approve** lalu **Merge pull request** ke `main`. Situs otomatis dibangun ulang oleh workflow `deploy.yml`.

Karena `.github/CODEOWNERS` memakai satu aturan catch-all `* @[GITHUB_OWNER]`, **setiap** PR membutuhkan persetujuan pemilik sebelum dapat digabungkan.

## 3. Mengatur Sorotan Beranda ("Sorotan")

Sorotan tidak lagi disimpan di front matter artikel. Daftar terurutnya berada di `data/sorotan.toml`:

```toml
slugs = ["judul-artikel-satu", "judul-artikel-dua"]
```

- Buka `/admin/` → koleksi **Sorotan**, pilih artikel lewat widget relasi, dan atur urutannya.
- Maksimal entri mengikuti `config.toml` → `extra.sorotan_max` (bawaan `5`).
- Hanya artikel **terbit** (`draft = false`) yang boleh masuk. Slug harus ada, unik, dan tidak berstatus draf; `scripts/validate.py` menolak pelanggaran.
- Penulis non-admin tidak dapat mengubah `data/sorotan.toml` karena file itu berada di luar `content/artikel/<slug>/`.

## 4. Menambah Penulis Baru

1. Buka `/admin/` → koleksi **Penulis** (atau buat PR yang menambah `content/penulis/<author_id>.md`).
2. Gunakan format ID 7 digit: tahun (4 digit) + angkatan ke- (1–9) + nomor urut (01–99), mis. `2000101`, atau `redaksi` (`author_id` harus sama dengan nama file `.md`). Isi **Bidang** dan **Jabatan** (wajib untuk anggota; redaksi boleh kosong); **Jabatan** dipilih dari 8 opsi resmi. **Foto** opsional: unggah ke `static/img/penulis/`, rasio persegi, JPG/WebP/PNG, maksimal 300 KB.
3. Isi **Username GitHub** (`extra.github_login`). Field ini **wajib** untuk peran `author` atau `admin`, harus berformat username GitHub yang valid, dan harus unik tanpa membedakan huruf besar/kecil. Peran `redaksi` tidak wajib mengisinya.
4. Hanya isi `bio`, `instagram`, atau `tiktok` (username polos tanpa `@`) jika penulis menyetujuinya. Jangan pernah memasukkan email atau nomor telepon.
5. Undang akun GitHub penulis tersebut ke repositori dengan izin **Write** agar ia dapat membuat branch `cms/...` dan membuka PR.
6. Jika organisasi memakai kebijakan persetujuan Fine-Grained PAT, setujui permintaan token penulis di **Organization Settings → Personal access tokens → Pending requests**.
7. Setelah PR penulis baru digabungkan, jalankan `make admin-config` agar halaman `/tulis/<author_id>/` untuk penulis tersebut dibuat saat build berikutnya.

## 5. Menarik Artikel, Menghapus, dan Menghapus Permanen

- **Tarik sementara:** Penulis atau admin mengubah `draft = true` pada `content/artikel/<slug>/index.md` lewat PR. Artikel hilang dari situs tanpa menghapus riwayat.
- **Hapus permanen:** Jika ada Issue permintaan hapus permanen yang valid, admin dapat menghapus folder `content/artikel/<slug>/` lewat PR (dihapus hanya oleh `admin_logins`). Pastikan pemohon memahami bahwa riwayat Git lama tetap ada di repositori publik.

## 6. Aturan yang Ditegakkan

- **Admin** (`extra.admin_logins`) boleh mengubah file apa pun, tetapi konten tetap divalidasi `scripts/validate.py`.
- **Penulis non-admin** hanya boleh menambah/mengubah file di dalam `content/artikel/<slug>/`; tidak boleh menghapus, mengganti nama, atau menyentuh file lain.
- Untuk artikel yang sudah ada, `author_id` dan `slug` diambil dari versi **BASE** dan tidak boleh berubah. Untuk artikel baru, `author_id` diambil dari versi PR.
- `author_id` harus terhubung ke `PR_AUTHOR` lewat `extra.github_login` pada `content/penulis/`; login yang tidak dikenal ditolak.
- Semua pesan penolakan menyebut file dan alasannya dalam bahasa Indonesia.

## 7. Proteksi Branch dan Batas Pengaman

- Aktifkan ruleset/branch protection untuk `main`: wajib Pull Request, wajib status check `validate`, wajib persetujuan CODEOWNERS, dan larang force-push/penghapusan branch.
- **Bypass ruleset hanya untuk pemilik.** Jangan menambahkan admin atau penulis ke daftar bypass. Pemilik yang melakukan push langsung ke `main` melewati pemeriksaan PR, tetapi `deploy.yml` tetap menjalankan `scripts/validate.py` sebelum build.
- Yang **tidak** ditegakkan oleh CMS: filter koleksi `/tulis/` hanya menyaring tampilan di browser. Otorisasi tulis yang sebenarnya ada di CI (`check_pr_rules.py`) dan persetujuan pemilik pada PR.
- Yang **tidak** bisa dijamin oleh CI saja: workflow `.github/workflows/` ikut dikendalikan PR. Karena itu persetujuan pemilik lewat CODEOWNERS adalah pengaman utama. Detail residual risk ada di `SECURITY.md`.
- Repositori ini **publik**. Jangan pernah menganggap file, riwayat Git, branch, atau token yang pernah tersimpan sebagai rahasia; apa pun yang pernah di-commit dapat dibaca publik.

## 8. Checklist Rilis (`make release-check`)

Sebelum peluncuran publik pertama kali, pastikan seluruh poin berikut terpenuhi:

1. `[GITHUB_OWNER]` di `config.toml`, `.github/CODEOWNERS`, dan dokumentasi sudah diganti.
2. `extra.admin_logins` di `config.toml` sudah berisi username GitHub admin.
3. Setiap penulis ber-peran `author`/`admin` sudah memiliki `extra.github_login` yang unik.
4. `content/organisasi/tentang.md` sudah diisi dan `extra.placeholder = false`.
5. `data/sorotan.toml` hanya berisi artikel terbit yang valid.
6. Jalankan `make admin-config && make check && make release-check` — semuanya harus **lolos** tanpa error.
