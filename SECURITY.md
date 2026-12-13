# Kebijakan Keamanan & Model Peran — HIPMMAST Media

Repositori ini bersifat **publik** dan menghasilkan situs statis tanpa server runtime, database, atau secret di dalam kode sumber.

## Model Peran

1. **Super Admin (`super_admin`)**: Pemilik GitHub Organization. Mengelola pengaturan organisasi, kebijakan fine-grained PAT, proteksi branch `main`, keanggotaan tim admin, dan otorisasi `GITHUB_OWNER`.
2. **Admin (`admin`)**: Kolaborator dengan akses **Write** dan anggota tim `@[GITHUB_OWNER]/admins` pada `.github/CODEOWNERS`. Berhak meninjau, memberi persetujuan, melakukan merge PR ke `main`, menambah profil penulis, menyetel `editor_pick`, serta menangani penghapusan permanen.
3. **Penulis (`author`)**: Kolaborator dengan akses **Write** pada repositori, **tanpa** hak merge langsung ke `main`. Penulis masuk melalui `/admin/` (Sveltia CMS) menggunakan Fine-Grained PAT, yang membuat branch `cms/<koleksi>/<slug>` dan membuka Pull Request.
4. **Redaksi (`redaksi`)**: Identitas editorial bersama (`content/penulis/redaksi.md`) yang dikelola admin.

## Pengamanan Repositori yang Wajib Aktif

- **Default workflow permissions:** `Read repository contents and packages permissions` (read-only).
- **Proteksi branch `main`:**
  - Wajib Pull Request sebelum merge.
  - Wajib minimal **1 approving review** (dengan *Require review from Code Owners* aktif).
  - Wajib status check `validate` lolos.
  - Tolak *force push* dan tolak *direct push* ke `main`.
- **Workflow PR (`validate.yml`):** Memakai trigger `pull_request` (tidak pernah `pull_request_target`) dengan izin `contents: read`.
- **Workflow deploy (`deploy.yml`):** Berjalan hanya dari `main` (push, jadwal harian, atau `workflow_dispatch`).
- **2FA:** Wajib aktif bagi seluruh admin dan pemilik organisasi.

## Risiko Residual & Mitigasi

- **Risiko residual:** Karena penulis adalah kolaborator dengan peran *Write* agar Sveltia CMS dapat membuat branch `cms/...` di repositori utama, penulis secara teknis dapat melakukan *push* ke branch non-`main` atau membuka PR yang menyentuh file di luar `content/artikel/`.
- **Mitigasi:**
  1. Branch `main` terkunci: tidak ada seorang pun yang dapat push langsung atau merge tanpa review admin.
  2. `.github/CODEOWNERS` mewajibkan persetujuan tim `@[GITHUB_OWNER]/admins` untuk setiap perubahan pada `.github/`, `scripts/`, `templates/`, `static/`, `config.toml`, `tools.versions`, dan data non-artikel.
  3. Workflow `validate.yml` hanya memakai izin `contents: read`, tidak memiliki akses ke secret/token deploy, dan tidak pernah menjalankan `pull_request_target`.
  4. `scripts/check_pr_rules.py` memblokir pengubahan `editor_pick = true`, pengubahan slug/folder artikel terbit, dan penghapusan file artikel oleh non-admin.
  5. `scripts/validate.py` memblokir email, nomor telepon, dan pola token rahasia di konten.

## Pelaporan Celah Keamanan

Jika menemukan celah keamanan (terutama yang berdampak pada `/admin/`, CSP, atau workflow CI), laporkan melalui fitur **GitHub Security Advisories** privat pada repositori ini, **jangan** membuka issue publik.
