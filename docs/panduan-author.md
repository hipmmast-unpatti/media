# Panduan Penulis — HIPMMAST Media

Panduan singkat ini menjelaskan cara menulis, mengirim, memperbaiki, dan menarik artikel di **HIPMMAST Media** melalui halaman editor pribadimu, `/tulis/<author_id>/`.

## 1. Persiapan Sebelum Menulis

1. Pastikan kamu punya akun GitHub gratis dan sudah diundang sebagai kolaborator (**Write**) oleh admin.
2. Pastikan admin sudah menambahkan profilmu di daftar penulis, termasuk **Username GitHub** (`extra.github_login`) yang harus sama dengan akun GitHub-mu. Kamu bisa mengecek nama pada menu pilih nama di `/ruang-penulis/`.
3. Buat **Fine-Grained Personal Access Token** sesuai [panduan-token.md](panduan-token.md).

## 2. Masuk ke Editor Pribadi (`/tulis/<author_id>/`)

1. Buka `/ruang-penulis/`, pilih namamu, lalu klik **Buka editor**. Tautan akan mengarah ke `/tulis/<author_id>/` milikmu.
2. Jika belum memilih nama, pilih namamu terlebih dahulu; tautan editor tidak akan membuka halaman penulis lain.
3. Klik **Sign In with Token**, lalu tempel (*paste*) Fine-Grained Token milikmu. Token hanya disimpan di browsermu sendiri (*localStorage*).
4. Halaman `/tulis/<author_id>/` hanya menampilkan artikel dengan `author_id` milikmu. Jangan memakai `/admin/`; halaman itu khusus pemilik/admin.
5. Untuk pengembangan/uji coba lokal tanpa GitHub, buka halaman `/tulis/<author_id>/` di browser berbasis Chromium (Chrome/Edge) dan pilih **Work with Local Repository**, lalu pilih folder proyek ini (tanpa perlu server proxy tambahan).

## 3. Menulis dan Mengirim Artikel

1. Buka koleksi **Artikel saya** → klik **New Artikel**.
2. Isi seluruh kolom wajib:
   - **Judul artikel**
   - **Ringkasan singkat** (maksimal 200 karakter)
   - **Tanggal terbit**
   - **Slug URL** (huruf kecil, angka, tanda hubung, contoh: `kabar-kampus-unpatti`) — jangan diubah setelah terbit.
   - **Kategori** (pilih tepat 1 kategori)
   - **Foto sampul** (lanskap, maksimal 500 KB) dan **Teks alternatif sampul (alt)**
   - **Isi artikel**
3. Kolom **Penulis** sudah terisi otomatis dengan `author_id` milikmu dan terkunci; kamu tidak dapat mengubahnya.
4. Jangan pernah menuliskan alamat email, nomor telepon, atau kata sandi/token di dalam artikel.
5. Klik **Save** untuk menyimpan sebagai draf di sistem antrean tinjauan (ini otomatis membuat Pull Request di GitHub).

Sorotan beranda **bukan** bagian dari formulir artikel. Admin mengatur daftar sorotan terpisah di `data/sorotan.toml`; penulis tidak perlu dan tidak dapat menyetelnya.

## 4. Arti Status Tulisan

- **Draf**: Masih dikerjakan di editor / PR masih berstatus draf (*Draft*).
- **Menunggu tinjauan**: Sudah siap ditinjau oleh admin redaksi (*In Review* / *Ready*).
- **Perlu revisi**: Admin meninggalkan catatan perbaikan pada Pull Request di GitHub.
- **Terbit**: Sudah disetujui dan digabungkan (*merged*) oleh admin ke situs publik.

## 5. Cara Memperbaiki Tulisan yang "Perlu revisi"

1. Baca catatan admin di halaman Pull Request GitHub.
2. Buka kembali artikelmu di `/tulis/<author_id>/` (pada papan **Workflow** atau koleksi **Artikel saya**).
3. Perbaiki bagian yang diminta, lalu klik **Save** lagi — perubahanmu otomatis masuk ke Pull Request yang sama.

## 6. Menarik Tulisan atau Meminta Hapus Permanen

- **Tarik dari publik (sementara):** Buka artikel yang sudah terbit di `/tulis/<author_id>/`, aktifkan **Tarik dari publik** (`draft = true`), lalu **Save** agar admin menyetujuinya. Artikel akan disembunyikan dari situs tanpa menghapus riwayat.
- **Minta hapus permanen:** Ajukan lewat formulir Issue GitHub *"Permintaan Hapus Permanen Artikel"* (`.github/ISSUE_TEMPLATE/hapus-permanen.yml`). Catatan jujur: meskipun file dihapus dari situs, riwayat Git tetap menyimpan versi sebelumnya di repositori publik.

## 7. Batas yang Kamu Perlu Tahu

- Kamu hanya boleh mengubah file di dalam `content/artikel/<slug>/` milikmu. Menghapus file, mengganti nama folder, mengubah `author_id`, atau mengubah `slug` artikel yang sudah terbit akan ditolak CI.
- Filter `/tulis/<author_id>/` hanya menyaring tampilan di browser. Yang benar-benar menjaga batas adalah CI dan persetujuan admin pada Pull Request.
- Repositori ini publik. Jangan mengunggah data pribadi atau rahasia apa pun.
