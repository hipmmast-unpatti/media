# Panduan Setup Manual (Langkah Manusia)

Semua langkah berikut harus dilakukan oleh manusia (Super Admin / Pemilik Organisasi) karena melibatkan pembuatan organisasi GitHub, pengaturan izin, dan pengujian login browser nyata.

## 1. Buat GitHub Organization & Repositori

1. Buat GitHub Organization baru (atau gunakan yang sudah ada), catat slug organisasinya untuk menggantikan `[GITHUB_OWNER]`.
2. Buat repositori **publik** bernama `hipmmast-media` di bawah organisasi tersebut.
3. Buat tim bernama `admins` di dalam organisasi (`@[GITHUB_OWNER]/admins`), lalu masukkan akun para admin redaksi ke dalamnya.
4. Pastikan setiap admin dan pemilik organisasi mengaktifkan **Two-Factor Authentication (2FA)**.

## 2. Perbarui Placeholder Sebelum Push Pertama (atau lewat PR Awal)

1. Di `config.toml`:
   - Ubah `github_owner = "[GITHUB_OWNER]"` menjadi slug organisasi GitHub yang sebenarnya.
   - Isi `admin_logins = ["username-admin-1", ...]` dengan daftar username GitHub admin yang berhak menyetel `editor_pick` dan menghapus artikel.
   - Konfirmasi dan perbarui info kontak organisasi (`instagram`, `tiktok`, `facebook_name`, `facebook_url`, `sekretariat`).
2. Di `.github/CODEOWNERS`: ganti `@[GITHUB_OWNER]/admins` dengan slug organisasi yang sebenarnya.
3. Di `docs/panduan-token.md` dan `docs/panduan-admin.md`: ganti `[GITHUB_OWNER]` jika diinginkan agar petunjuk untuk penulis akurat.
4. Di `content/organisasi/tentang.md`: tulis profil resmi organisasi dan ubah `placeholder = false`.
5. Jalankan secara lokal:
   ```bash
   make admin-config
   make check
   make release-check
   ```
   Pastikan ketiganya lolos tanpa error.
6. Hubungkan remote dan lakukan `git push -u origin main`.

> Anda juga dapat melihat perintah `gh` CLI pembantu melalui `bash scripts/setup_github.sh` (hanya mencetak perintah kecuali dijalankan dengan `--apply`).

## 3. Pengaturan GitHub Repository & Keamanan

Di halaman repositori GitHub **Settings**:

1. **Actions → General → Workflow permissions:**
   - Pilih **Read repository contents and packages permissions**.
2. **Pages:**
   - **Source:** pilih **GitHub Actions**.
   - *(Opsional domain kustom)*: tambahkan file `static/CNAME` berisi nama domain Anda dan atur DNS sesuai panduan GitHub Pages.
3. **Organization Settings → Personal access tokens → Settings (Fine-grained tokens):**
   - Pastikan **Allow access via fine-grained personal access tokens** aktif.
   - Disarankan tetap mengaktifkan **Require administrator approval** agar pemilik organisasi menyetujui tiap token penulis baru.
4. **Branches / Rulesets — Proteksi branch `main`:**
   - Aktifkan **Require a pull request before merging**:
     - Required approvals: **1**
     - Aktifkan **Require review from Code Owners**
   - Aktifkan **Require status checks to pass before merging**:
     - Tambahkan status check wajib: **`validate`**
   - Aktifkan **Do not allow bypassing the above settings** (termasuk admin agar konsisten, atau sesuai kebijakan tim).
   - Tolak *force pushes* dan *deletions*, dan nonaktifkan *direct pushes*.
5. **Collaborators and teams:**
   - Beri tim `@[GITHUB_OWNER]/admins` akses **Write** (atau **Maintain** untuk admin yang mengelola merge).
   - Undang penulis dengan peran **Write** (tanpa hak melewati proteksi `main`).

## 4. Checklist Pengujian Live CMS `/admin/` & CSP di Browser Nyata

Bagian ini **tidak dapat diuji** tanpa browser dan akun GitHub nyata, sehingga wajib diuji oleh admin setelah deploy pertama:

1. Buka `https://<owner>.github.io/hipmmast-media/admin/` (atau domain kustom Anda) dengan **DevTools → Console & Network** terbuka.
2. Verifikasi tidak ada error **Content-Security-Policy (CSP)** yang memblokir:
   - `./sveltia-cms.js` dan `./chunks/*.js` (`'self'`)
   - `https://api.github.com` dan `https://www.githubstatus.com` (`connect-src`)
   - `https://*.githubusercontent.com` (`img-src` avatar)
   - `https://cdn.jsdelivr.net` (`font-src`) dan `https://unpkg.com` (terjemahan `id`)
3. Klik **Sign In with Token**, masukkan Fine-Grained Token uji (izin `Contents: R/W` + `Pull requests: R/W`).
4. Buat 1 artikel uji di koleksi **Artikel**, unggah gambar sampul, lalu klik **Save**:
   - Pastikan Sveltia CMS membuat branch `cms/artikel/...` dan membuka PR di GitHub.
   - Pastikan workflow `validate` berjalan otomatis pada PR tersebut dan lolos.
5. Tutup/discard PR uji jika hanya untuk verifikasi.
6. Uji juga pembukaan deep link dari halaman `/ruang-penulis/` (`Ubah` / `Tarik dari publik`) ke `/admin/#/collections/artikel/entries/<slug>/index`.

## 5. Catatan Jadwal Harian Agenda

Workflow `.github/workflows/deploy.yml` memiliki cron harian pukul `15:00 UTC` (`00:00 WIT`) untuk memperbarui status agenda (*Akan datang* / *Sudah lewat*). GitHub otomatis menonaktifkan workflow terjadwal jika repositori tidak memiliki aktivitas commit selama ~60 hari; jika terjadi, aktifkan kembali dari tab **Actions** atau jalankan **Run workflow** secara manual.
