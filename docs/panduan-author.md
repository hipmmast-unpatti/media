# Panduan Penulis — HIPMMAST Media

Panduan singkat ini menjelaskan cara menulis, mengirim, memperbaiki, dan menarik artikel di **HIPMMAST Media** melalui halaman editor `/admin/`.

## 1. Persiapan Sebelum Menulis

1. Pastikan kamu punya akun GitHub gratis dan sudah diundang sebagai kolaborator (**Write**) oleh admin.
2. Pastikan admin sudah menambahkan profilmu di daftar penulis (kamu bisa mengeceknya di menu pilih nama pada `/ruang-penulis/`).
3. Buat **Fine-Grained Personal Access Token** sesuai [panduan-token.md](panduan-token.md).

## 2. Masuk ke Editor (`/admin/`)

1. Buka `/admin/` di browser.
2. Klik **Sign In with Token**.
3. Tempel (*paste*) Fine-Grained Token milikmu. Token hanya disimpan di browsermu sendiri (*localStorage*).
4. Untuk pengembangan/uji coba lokal tanpa GitHub, buka `/admin/` di browser berbasis Chromium (Chrome/Edge) dan pilih **Work with Local Repository**, lalu pilih folder proyek ini (tanpa perlu server proxy tambahan).

## 3. Menulis dan Mengirim Artikel

1. Buka koleksi **Artikel** → klik **New Artikel**.
2. Isi seluruh kolom wajib:
   - **Judul artikel**
   - **Ringkasan singkat** (maksimal 200 karakter)
   - **Tanggal terbit**
   - **Slug URL** (huruf kecil, angka, tanda hubung, contoh: `kabar-kampus-unpatti`) — jangan diubah setelah terbit.
   - **Kategori** (pilih tepat 1 kategori)
   - **Penulis** (pilih namamu)
   - **Foto sampul** (lanskap, maksimal 500 KB) dan **Teks alternatif sampul (alt)**
   - **Isi artikel**
   - Biarkan **Pilihan editor** mati (`false`) — hanya admin yang boleh mengaktifkannya.
3. Jangan pernah menuliskan alamat email, nomor telepon, atau kata sandi/token di dalam artikel.
4. Klik **Save** untuk menyimpan sebagai draf di sistem antrean tinjauan (ini otomatis membuat Pull Request di GitHub).

## 4. Arti Status Tulisan

- **Draf**: Masih dikerjakan di editor / PR masih berstatus draf (*Draft*).
- **Menunggu tinjauan**: Sudah siap ditinjau oleh admin redaksi (*In Review* / *Ready*).
- **Perlu revisi**: Admin meninggalkan catatan perbaikan pada Pull Request di GitHub.
- **Terbit**: Sudah disetujui dan digabungkan (*merged*) oleh admin ke situs publik.

## 5. Cara Memperbaiki Tulisan yang "Perlu revisi"

1. Baca catatan admin di halaman Pull Request GitHub.
2. Buka kembali artikelmu di `/admin/` (pada papan **Workflow** atau koleksi **Artikel**).
3. Perbaiki bagian yang diminta, lalu klik **Save** lagi — perubahanmu otomatis masuk ke Pull Request yang sama.

## 6. Menarik Tulisan atau Meminta Hapus Permanen

- **Tarik dari publik (sementara):** Buka artikel yang sudah terbit di `/admin/`, aktifkan **Tarik dari publik** (`draft = true`), lalu **Save** agar admin menyetujuinya. Artikel akan disembunyikan dari situs tanpa menghapus riwayat.
- **Minta hapus permanen:** Ajukan lewat formulir Issue GitHub *"Permintaan Hapus Permanen Artikel"* (`.github/ISSUE_TEMPLATE/hapus-permanen.yml`). Catatan jujur: meskipun file dihapus dari situs, riwayat Git tetap menyimpan versi sebelumnya di repositori publik.
