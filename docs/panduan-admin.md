# Panduan Admin — HIPMMAST Media

Panduan operasional untuk admin redaksi dan pemilik organisasi (`@[GITHUB_OWNER]/admins`).

## 1. Peran & Tanggung Jawab

- **Super Admin**: Pemilik GitHub Organization `[GITHUB_OWNER]`. Mengatur proteksi branch `main`, kebijakan Fine-Grained Token, keanggotaan admin/penulis, dan halaman GitHub Pages.
- **Admin**: Kolaborator dengan akses **Write** dan tercatat di Team `@[GITHUB_OWNER]/admins` (`.github/CODEOWNERS`) serta di `config.toml` → `extra.admin_logins`.

## 2. Meninjau & Menerbitkan Artikel (Pull Request)

1. Buka tab **Pull Requests** pada repositori `[GITHUB_OWNER]/hipmmast-media` di GitHub.
2. Pastikan pemeriksaan otomatis **`validate`** berwarna hijau (lolos `validate.py`, unit test, `check_pr_rules.py`, `check_no_prototype.py`, dan build Zola).
3. Tinjau isi tulisan, foto sampul, `cover_alt`, dan pastikan tidak ada data pribadi (email/HP).
4. Jika perlu perbaikan, pilih **Request changes** pada tinjauan PR dan tulis catatan yang jelas untuk penulis. Status ini setara dengan **"Perlu revisi"**.
5. Jika sudah layak terbit, klik **Approve** lalu **Merge pull request** ke `main`. Situs otomatis dibangun ulang oleh workflow `deploy.yml`.

## 3. Menyetel `editor_pick` ("Pilihan editor")

- Penulis biasa tidak diizinkan menyetel `editor_pick = true` (diblokir oleh `scripts/check_pr_rules.py`).
- Admin dapat mengubah `editor_pick = true` melalui PR atas nama akun yang terdaftar di `config.toml` → `extra.admin_logins`, atau menyunting langsung sebelum/sesudah merge melalui PR baru dari admin.

## 4. Menambah Penulis Baru

1. Buka `/admin/` → koleksi **Penulis** (atau buat PR yang menambah `content/penulis/a-XXXX.md`).
2. Gunakan format ID `a-0001`, `a-0002`, dst. (`author_id` harus sama dengan nama file `.md`).
3. Hanya isi `bio`, `instagram`, atau `tiktok` (username polos tanpa `@`) jika penulis menyetujuinya. Jangan pernah memasukkan email atau nomor telepon.
4. Undang akun GitHub penulis tersebut ke repositori dengan izin **Write**.
5. Jika organisasi memakai kebijakan persetujuan Fine-Grained PAT, setujui permintaan token penulis di **Organization Settings → Personal access tokens → Pending requests**.

## 5. Menarik Artikel & Menghapus Permanen

- **Tarik sementara:** Ubah `draft = true` pada `content/artikel/<slug>/index.md` lewat PR.
- **Hapus permanen:** Jika ada Issue permintaan hapus permanen yang valid, admin dapat menghapus folder `content/artikel/<slug>/` lewat PR (diizinkan untuk `admin_logins`). Pastikan pemohon memahami bahwa riwayat Git lama tetap ada di repositori publik.

## 6. Checklist Rilis (`make release-check`)

Sebelum peluncuran publik pertama kali, pastikan seluruh poin berikut terpenuhi:
1. `[GITHUB_OWNER]` di `config.toml`, `.github/CODEOWNERS`, dan dokumentasi sudah diganti.
2. `extra.admin_logins` di `config.toml` sudah berisi username GitHub admin.
3. `content/organisasi/tentang.md` sudah diisi dan `extra.placeholder = false`.
4. Jalankan `make admin-config && make check && make release-check` — semuanya harus **lolos** tanpa error.
