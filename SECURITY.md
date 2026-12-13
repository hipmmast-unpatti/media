# Kebijakan Keamanan & Model Peran — HIPMMAST Media

Repositori ini bersifat **publik** dan menghasilkan situs statis tanpa server runtime, database, atau secret di dalam kode sumber. Apa pun yang pernah di-commit—termasuk yang kemudian dihapus—harus dianggap dapat dibaca publik selamanya.

## Model Peran

1. **Pemilik (`super_admin`)**: Pemilik GitHub Organization `[GITHUB_OWNER]`. Mengelola pengaturan organisasi, kebijakan fine-grained PAT, proteksi branch `main`, daftar bypass ruleset (**hanya pemilik**), keanggotaan kolaborator, dan halaman GitHub Pages.
2. **Admin (`admin`)**: Kolaborator dengan akses **Write** dan username GitHub-nya tercatat di `config.toml` → `extra.admin_logins`. Berhak meninjau, menyetujui, dan menggabungkan PR, menambah profil penulis, mengatur **Sorotan** (`data/sorotan.toml`) melalui `/admin/`, serta menangani penghapusan permanen. Perubahan admin tetap divalidasi `scripts/validate.py`.
3. **Penulis (`author`)**: Kolaborator dengan akses **Write** pada repositori, **tanpa** hak merge ke `main`. Penulis memakai halaman `/tulis/<author_id>/` (Sveltia CMS) dengan Fine-Grained PAT. Setiap penyimpanan membuat branch `cms/<koleksi>/<slug>` dan Pull Request.
4. **Redaksi (`redaksi`)**: Identitas editorial bersama (`content/penulis/redaksi.md`) yang dikelola admin. Tidak wajib memiliki `github_login`.

## Pemisahan Halaman CMS

- `/admin/` adalah halaman **pemilik/admin**. Koleksi artikel di sana bersifat lihat/hapus saja (`create: false`, semua field `readonly`), sedangkan koleksi Penulis, Agenda, Pengumuman, Halaman, dan Sorotan memakai `publish_mode: simple`.
- `/tulis/<author_id>/` dibuat otomatis untuk setiap penulis ber-peran `author`. Halamannya hanya memuat koleksi Artikel yang difilter ke `author_id` tersebut, dengan `author_id` terkunci, `delete: false`, dan `publish_mode: editorial_workflow`.
- Halaman publik tidak pernah menautkan `/admin/`. `/tulis/` dan `/admin/` memakai `noindex`, `robots.txt` menolak keduanya, dan sitemap mengecualikannya.
- Filter koleksi `/tulis/` hanyalah penyaring tampilan di browser. Otorisasi tulis yang sebenarnya ditegakkan di CI dan persetujuan pemilik pada PR.

## Pengamanan Repositori yang Wajib Aktif

- **Default workflow permissions:** `Read repository contents and packages permissions` (read-only).
- **Ruleset/proteksi branch `main`:**
  - Wajib Pull Request sebelum merge.
  - Wajib minimal **1 approving review** dengan *Require review from Code Owners* aktif. `.github/CODEOWNERS` memakai satu aturan catch-all `* @[GITHUB_OWNER]` sehingga **setiap** PR membutuhkan persetujuan pemilik.
  - Wajib status check `validate` lolos.
  - Tolak *force push*, penghapusan branch, dan *direct push* ke `main`.
  - **Bypass ruleset hanya untuk pemilik.** Jangan menambahkan admin atau penulis ke daftar bypass.
- **Workflow PR (`validate.yml`):** Memakai trigger `pull_request` (tidak pernah `pull_request_target`) dengan izin `contents: read`.
- **Workflow deploy (`deploy.yml`):** Berjalan hanya dari `main` (push, jadwal harian, atau `workflow_dispatch`) dan menjalankan `scripts/validate.py` sebelum build, sehingga push langsung oleh pemilik tetap divalidasi.
- **2FA:** Wajib aktif bagi seluruh admin dan pemilik organisasi.

## Aturan Otorisasi PR (`scripts/check_pr_rules.py`)

- **Admin** yang terdaftar di `extra.admin_logins` boleh mengubah file apa pun.
- **Penulis non-admin** hanya boleh menambah/mengubah file di dalam `content/artikel/<slug>/`; penghapusan, penamaan ulang/pemindahan, dan file di luar folder itu ditolak.
- Artikel yang sudah ada mengambil `author_id` dan `slug` dari versi **BASE** dan tidak boleh mengubah keduanya. Artikel baru mengambil `author_id` dari versi PR.
- `author_id` harus terhubung ke akun pembuat PR lewat `extra.github_login` di `content/penulis/` (perbandingan tanpa membedakan huruf besar/kecil). Login tidak dikenal atau tidak cocok ditolak.
- Login ganda (duplikat tanpa membedakan huruf besar/kecil) dan format username yang tidak valid ditolak `scripts/validate.py`.
- Pesan penolakan menyebut nama file dan alasan dalam bahasa Indonesia.

## Risiko Residual & Mitigasi

- **Penulis adalah kolaborator Write.** Itu diperlukan agar Sveltia CMS dapat membuat branch `cms/...` dan PR. Secara teknis penulis dapat push ke branch non-`main` atau membuka PR yang menyentuh file lain, tetapi aturan di atas menolaknya dan `main` tetap terkunci.
- **Workflow CI ikut dikendalikan PR.** Karena `.github/workflows/` berada di dalam repositori, PR dapat mengubah workflow yang menjalankannya. `validate.yml` mengurangi dampak dengan menjalankan skrip dan denylist dari checkout **BASE** yang tepercaya, tetapi ini bukan jaminan mutlak. **Persetujuan pemilik melalui CODEOWNERS adalah pengaman utama.**
- **Push langsung pemilik melewati pemeriksaan PR.** `deploy.yml` tetap menjalankan validasi konten sebelum build, tetapi aturan otorisasi PR tidak berlaku pada push langsung. Karena itu bypass ruleset hanya boleh dipegang pemilik.
- **Semua yang pernah di-commit bersifat publik.** Riwayat Git tidak hilang saat file dihapus. Jangan pernah menulis email, nomor telepon, token, atau data pribadi ke konten.

## Pelaporan Celah Keamanan

Jika menemukan celah keamanan (terutama yang berdampak pada `/admin/`, `/tulis/`, CSP, aturan PR, atau workflow CI), laporkan melalui fitur **GitHub Security Advisories** privat pada repositori ini, **jangan** membuka issue publik.
