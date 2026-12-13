# Panduan Token GitHub untuk Penulis

Untuk masuk ke editor pribadi `/tulis/<author_id>/` (atau `/admin/` untuk pemilik/admin) tanpa server tambahan, HIPMMAST Media memakai **Fine-Grained Personal Access Token** dari GitHub. Token ini hanya memberi izin ke **satu repositori** ini saja dan bisa dicabut kapan saja.

> **Penting:** **Jangan pernah** memakai *Classic Personal Access Token* (`Tokens (classic)`), karena token klasik membuka akses ke semua repositori di akunmu.

## Syarat Organisasi GitHub

Berdasarkan dokumentasi resmi GitHub, Fine-Grained Token untuk repositori organisasi mensyaratkan repositori berada di bawah **GitHub Organization** (`[GITHUB_OWNER]`) dan organisasi tersebut mengizinkan penggunaan Fine-Grained Token. Jika organisasi menyalakan aturan persetujuan admin, permintaan tokenmu akan berstatus menunggu sampai disetujui oleh pemilik organisasi.

## Langkah Membuat Token

1. Masuk ke akun GitHub milikmu.
2. Buka **Settings** (ikon profil kanan atas) → gulir ke bawah ke **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → klik **Generate new token**.
3. Isi **Token name** (misalnya: `HIPMMAST Media Editor`).
4. Pada **Expiration**, pilih masa berlaku singkat (disarankan **30 hari** atau maksimal **90 hari**).
5. Pada **Resource owner**, pilih organisasi **`[GITHUB_OWNER]`**.
6. Pada **Repository access**, pilih **Only select repositories** → pilih **`hipmmast-media`**.
7. Pada **Permissions** → **Repository permissions**, atur **hanya** izin berikut:
   - **Contents**: **Read and write**
   - **Pull requests**: **Read and write**
   - *(Metadata: Read-only akan otomatis aktif dari GitHub)*
8. Biarkan semua izin lain tetap **No access**.
9. Klik **Generate token** (atau **Request token** jika organisasi mewajibkan persetujuan admin).
10. Salin token yang muncul (dimulai dengan `github_pat_...`) dan simpan di tempat aman. **Jangan pernah membagikan token ini ke siapa pun**, termasuk kepada admin atau ke dalam tulisan.

## Cara Memakai di `/tulis/<author_id>/`

1. Buka `/ruang-penulis/`, pilih namamu, lalu klik **Buka editor** agar diarahkan ke `/tulis/<author_id>/` milikmu. Pemilik/admin dapat membuka `/admin/` langsung.
2. Klik **Sign In with Token**.
3. Tempel tokenmu lalu konfirmasi. Jika kamu memakai perangkat bersama/umum, klik **Keluar** (*Sign Out*) dan hapus data situs di browser setelah selesai.
