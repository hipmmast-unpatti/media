# Panduan Setup Manual (Langkah Manusia)

Semua langkah berikut harus dilakukan oleh manusia (Super Admin / Pemilik Organisasi) karena melibatkan pembuatan organisasi GitHub, pengaturan izin, dan pengujian login browser nyata.

## 1. Buat GitHub Organization & Repositori

1. Buat GitHub Organization baru (atau gunakan yang sudah ada), catat slug organisasinya untuk menggantikan `[GITHUB_OWNER]`.
2. Buat repositori **publik** bernama `hipmmast-media` di bawah organisasi tersebut.
3. Pastikan akun pemilik organisasi yang akan menjadi penerima persetujuan CODEOWNERS sudah diketahui username GitHub-nya. Tim `admins` boleh dibuat untuk kolaborasi, tetapi `.github/CODEOWNERS` memakai aturan catch-all ke pemilik, bukan tim.
4. Pastikan setiap admin dan pemilik organisasi mengaktifkan **Two-Factor Authentication (2FA)**.

## 2. Perbarui Placeholder Sebelum Push Pertama (atau lewat PR Awal)

1. Di `config.toml`:
   - Ubah `github_owner = "[GITHUB_OWNER]"` menjadi slug organisasi GitHub yang sebenarnya.
   - Isi `admin_logins = ["username-admin-1", ...]` dengan daftar username GitHub admin yang boleh mengubah file apa pun lewat PR.
   - Konfirmasi dan perbarui info kontak organisasi (`instagram`, `tiktok`, `facebook_name`, `facebook_url`, `sekretariat`).
2. Di `.github/CODEOWNERS`: ganti `@[GITHUB_OWNER]` dengan username pemilik organisasi (satu aturan catch-all `*`; tidak ada aturan path tambahan).
3. Di `content/penulis/*.md`: isi `extra.github_login` untuk setiap penulis ber-peran `author` atau `admin` dengan username GitHub mereka yang sebenarnya. Pastikan unik tanpa membedakan huruf besar/kecil. Peran `redaksi` boleh kosong.
4. Di `docs/panduan-token.md`, `docs/panduan-admin.md`, dan `docs/panduan-author.md`: ganti `[GITHUB_OWNER]` jika diinginkan agar petunjuk untuk penulis akurat.
5. Di `content/organisasi/tentang.md`: tulis profil resmi organisasi dan ubah `placeholder = false`.
6. Periksa `data/sorotan.toml`; biarkan `slugs = []` sampai ada artikel terbit yang layak disorot.
7. Jalankan secara lokal:
   ```bash
   make admin-config
   make check
   make release-check
   ```
   Pastikan ketiganya lolos tanpa error.
8. Hubungkan remote dan lakukan `git push -u origin main`.

> Anda juga dapat melihat perintah `gh` CLI pembantu melalui `bash scripts/setup_github.sh` (hanya mencetak perintah kecuali dijalankan dengan `--apply`).

## 3. Pengaturan GitHub Repository & Keamanan

Di halaman repositori GitHub **Settings**:

1. **Actions → General → Workflow permissions:**
   - Pilih **Read repository contents and packages permissions**.
2. **Pages:**
   - **Source:** pilih **GitHub Actions**.
   - *(Opsional domain kustom)*: tambahkan file `static/CNAME` berisi nama domain Anda dan atur DNS sesuai panduan GitHub Pages.
3. **General → Pull Requests:**
   - Aktifkan **Allow auto-merge** agar tombol publikasi/peninjauan CMS dapat memakai auto-merge setelah status check `validate` dan persetujuan pemilik terpenuhi. Auto-merge **tidak** melewati CODEOWNERS atau ruleset.
   - Aktifkan **Automatically delete head branches** (opsional) agar branch `cms/...` bekas PR dibersihkan.
4. **Organization Settings → Personal access tokens → Settings (Fine-grained tokens):**
   - Pastikan **Allow access via fine-grained personal access tokens** aktif.
   - Disarankan tetap mengaktifkan **Require administrator approval** agar pemilik organisasi menyetujui tiap token penulis baru.
   - Untuk setiap penulis/admin, buat token dengan akses **hanya ke repositori `hipmmast-media`** dan izin:
     - **Contents:** Read and write
     - **Pull requests:** Read and write
     - **Metadata:** Read-only (otomatis)
   - Jangan berikan izin ke repositori lain, dan cabut token yang tidak lagi dipakai.
5. **Branches / Rulesets — Proteksi branch `main`:**
   - Aktifkan **Require a pull request before merging**:
     - Required approvals: **1**
     - Aktifkan **Require review from Code Owners** (CODEOWNERS catch-all ke pemilik).
   - Aktifkan **Require status checks to pass before merging**:
     - Tambahkan status check wajib: **`validate`**
   - Aktifkan **Do not allow bypassing the above settings**, lalu tambahkan **hanya akun pemilik** ke daftar bypass ruleset jika benar-benar diperlukan. Jangan menambahkan admin atau penulis ke bypass.
   - Tolak *force pushes* dan *deletions*, dan nonaktifkan *direct pushes*.
6. **Collaborators and teams:**
   - Beri admin akses **Write** (atau **Maintain** untuk admin yang mengelola merge).
   - Undang penulis dengan peran **Write** (tanpa hak melewati proteksi `main`).

## 4. Checklist Pengujian Live CMS `/admin/` & `/tulis/` + CSP di Browser Nyata

Bagian ini **tidak dapat diuji** tanpa browser dan akun GitHub nyata, sehingga wajib diuji oleh admin setelah deploy pertama:

1. Buka `https://<owner>.github.io/hipmmast-media/admin/` (atau domain kustom Anda) dengan **DevTools → Console & Network** terbuka.
2. Verifikasi tidak ada error **Content-Security-Policy (CSP)** yang memblokir:
   - `./sveltia-cms.js` dan `./chunks/*.js` (`'self'`)
   - `https://api.github.com` dan `https://www.githubstatus.com` (`connect-src`)
   - `https://*.githubusercontent.com` (`img-src` avatar)
   - `https://cdn.jsdelivr.net` (`font-src`) dan `https://unpkg.com` (terjemahan `id`)
3. Klik **Sign In with Token**, masukkan Fine-Grained Token uji (izin `Contents: R/W` + `Pull requests: R/W`).
4. Di `/admin/`, pastikan koleksi **Artikel** tidak punya tombol tambah, semua field hanya-baca, tetapi hapus dan papan Editorial Workflow tetap tersedia. Uji juga koleksi **Sorotan** untuk mengubah urutan `data/sorotan.toml`.
5. Buka `/tulis/<author_id>/` milik seorang penulis uji (halaman ini memakai bundel `../../admin/sveltia-cms.js` yang sama). Verifikasi CSP tidak error, `author_id` terkunci, dan hanya artikel milik penulis tersebut yang tampil.
6. Buat 1 artikel uji dari `/tulis/<author_id>/`, unggah gambar sampul, lalu klik **Save**:
   - Pastikan Sveltia CMS membuat branch `cms/artikel/...` dan membuka PR di GitHub.
   - Pastikan workflow `validate` berjalan otomatis pada PR tersebut dan lolos.
7. Tutup/discard PR uji jika hanya untuk verifikasi.
8. Uji juga pembukaan deep link dari halaman `/ruang-penulis/` (`Ubah` / `Tarik dari publik`) ke `/tulis/<author_id>/#/collections/artikel/entries/<slug>/index`. Saat belum ada nama penulis yang dipilih, halaman harus menampilkan pemilih nama terlebih dahulu, bukan langsung membuka editor.

## 5. Catatan Jadwal Harian Agenda

Workflow `.github/workflows/deploy.yml` memiliki cron harian pukul `15:00 UTC` (`00:00 WIT`) untuk memperbarui status agenda (*Akan datang* / *Sudah lewat*). GitHub otomatis menonaktifkan workflow terjadwal jika repositori tidak memiliki aktivitas commit selama ~60 hari; jika terjadi, aktifkan kembali dari tab **Actions** atau jalankan **Run workflow** secara manual.
