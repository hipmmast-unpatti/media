# Catatan Penyesuaian Copy Desain (`COPY-CHANGES.md`)

Seluruh microcopy antarmuka desain dipertahankan semaksimal mungkin. Penyesuaian minimal berikut dilakukan agar teks di situs publik **jujur dan akurat** terhadap arsitektur statis + Sveltia CMS Mode A (Fine-Grained PAT + Pull Request GitHub):

1. **Masuk ke Editor (`/untuk-penulis/`, `/panduan-penulis/`, `/ruang-penulis/`)**
   - **Desain:** Menyebut *"Masuk dengan GitHub"* dan *"Kami tidak menyimpan kata sandi."*
   - **Implementasi:** Tombol tetap bertuliskan *"Masuk dengan GitHub"* / *"Buka editor"* dan mengarah ke `/tulis/<author_id>/` setelah penulis memilih namanya (pemilik/admin memakai `/admin/`), disertai penjelasan singkat bahwa login memakai **Fine-Grained Personal Access Token GitHub** (disimpan lokal di browser, tanpa kata sandi dan tanpa server login eksternal).

2. **Tarik dari publik & Edit di Ruang Penulis (`/ruang-penulis/`)**
   - **Desain:** Kartu artikel di tab *Tulisanku* menampilkan tombol *"Ubah"* dan *"Tarik dari publik"* serta info *"Tulisan yang masih diproses ada di editor."*
   - **Implementasi:** Karena halaman publik tidak melakukan `fetch` ke API GitHub, tombol *"Ubah"* dan *"Tarik dari publik"* diarahkan langsung ke deep link entri di Sveltia CMS (`/tulis/<author_id>/#/collections/artikel/entries/<slug>/index`) sesuai nama yang dipilih penulis, tempat penulis mengubah artikel atau menyetel `draft = true`. Jika belum ada nama terpilih, pemilih nama ditampilkan lebih dahulu.

3. **Hapus Permanen (`/untuk-penulis/`, `/ruang-penulis/`)**
   - **Desain:** *"Minta hapus permanen — Untuk kasus khusus. Diajukan lewat GitHub dan dihapus oleh admin."*
   - **Implementasi:** Tautan diarahkan ke formulir Issue GitHub `.github/ISSUE_TEMPLATE/hapus-permanen.yml` (dengan catatan di halaman bahwa riwayat Git tetap menyimpan versi lama).

4. **Paginasi ("Muat lebih banyak")**
   - **Desain:** Tombol *"Muat lebih banyak"* dan indikator *"Halaman X dari Y"*.
   - **Implementasi:** Karena situs statis tanpa API/fetch pada halaman publik, *"Muat lebih banyak"* diimplementasikan sebagai tautan navigasi standar ke halaman paginasi berikutnya (`paginator.next`) sehingga tetap berfungsi penuh tanpa JavaScript.

5. **Halaman Tentang (`/organisasi/tentang/`)**
   - **Desain:** Tidak memiliki layar khusus di paket Stitch; di navigasi bawah Organisasi terdapat tab *Tentang*.
   - **Implementasi:** Menampilkan teks resmi dari `content/organisasi/tentang.md`, atau kalimat netral `"Halaman ini sedang disiapkan oleh admin."` selama `extra.placeholder = true`.

6. **Tautan Media Sosial Organisasi (`/organisasi/` & Footer)**
   - **Desain:** Memakai tautan placeholder `#facebook`, `#tiktok`, `#instagram` dengan nilai `@hipmmast.unpatti` / `HIPMMAST Cab. Unpatti Ambon`.
   - **Implementasi:** Dibaca dari `config.toml [extra]`; jika URL belum dikonfirmasi admin (`facebook_url = ""`), kartu/ikon dirender aman tanpa `href="#"` (atau diarahkan ke `/organisasi/` sebagai pusat informasi kontak).
