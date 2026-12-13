# Catatan Keputusan Arsitektur & Implementasi (`DECISIONS.md`)

1. **Mode Sveltia CMS: MODE A (`publish_mode: editorial_workflow`) + `auth_methods: [token]`**
   - *Konteks:* Bagian 1 melarang OAuth proxy/Cloudflare/VPS. Bagian 5.1 mewajibkan verifikasi login server-less dan `editorial_workflow`.
   - *Keputusan:* Memilih **Mode A** (`editorial_workflow`) dengan `auth_methods: [token]` (Fine-Grained PAT). PKCE GitHub saat ini belum diimplementasikan di Sveltia CMS v5.7.5 (menunggu GitHub).
   - *Konsekuensi:* Penulis memerlukan akun GitHub + izin Write + Fine-Grained PAT; admin mengulas & merge PR di GitHub.

2. **Distribusi Sveltia CMS: Ekstrak `sveltia-cms.js` dan `chunks/`**
   - *Konteks:* Sveltia CMS v5.7.5 `dist/sveltia-cms.js` memuat modul opsional (`toml.js`, `workflow.js`, `fs.js`, `git.js`, WASM WebP) dari folder `chunks/` di sebelah skrip.
   - *Keputusan:* `scripts/fetch_cms.py` mengekstrak `package/dist/sveltia-cms.js` dan `package/dist/chunks/` ke `static/admin/` (keduanya git-ignored) setelah verifikasi integritas `sha512`.

3. **Pinning GitHub Actions dengan Commit SHA**
   - *Keputusan:* Seluruh 5 official actions (`checkout`, `setup-python`, `configure-pages`, `upload-pages-artifact`, `deploy-pages`) dipin dengan full 40-char commit SHA yang diverifikasi langsung dari tag rilis GitHub API terbaru pada waktu build.

4. **Rute `/organisasi/agenda/` dan `/organisasi/pengumuman/` di Zola**
   - *Konteks:* Bagian 4 menetapkan file konten di `content/agenda/<slug>.md` dan `content/pengumuman/<slug>.md`, sementara struktur URL final adalah `/organisasi/agenda/` dan `/organisasi/pengumuman/`. Di Zola 0.23.6, section `_index.md` tidak mendukung override `path` URL.
   - *Keputusan:* File data tetap berada di `content/agenda/` dan `content/pengumuman/` (dengan `_index.md`), sedangkan halaman publik `/organisasi/agenda/` dan `/organisasi/pengumuman/` dilayani oleh `content/organisasi/agenda.md` dan `content/organisasi/pengumuman.md` yang mengambil item melalui `get_section(path="agenda/_index.md")` dan `get_section(path="pengumuman/_index.md")`.

5. **Ikon Self-Hosted: Inline SVG Macro (`templates/macros/icons.html`)**
   - *Konteks:* Bagian 7 F1 menyarankan inline SVG di `templates/macros/icons.html` sebagai pilihan utama agar bebas permintaan jaringan ke Google Fonts saat runtime.
   - *Keputusan:* Menggunakan inline SVG Material Symbols Outlined (termasuk varian `FILL` 0/1 seperti `bookmark` dan `star`) di `templates/macros/icons.html`, sehingga `fonts.googleapis.com` tidak pernah dipanggil di halaman publik.

6. **Format Tanggal Indonesia ("13 Des 2026")**
   - *Keputusan:* Menggunakan makro lookup bulan bahasa Indonesia (`Jan`, `Feb`, `Mar`, `Apr`, `Mei`, `Jun`, `Jul`, `Agu`, `Sep`, `Okt`, `Nov`, `Des`) pada `templates/macros/ui.html` agar konsisten di seluruh platform tanpa bergantung pada dukungan locale OS pada filter `date`.

7. **Pengujian PII/Rahasia di Unit Test Tanpa Menyimpan Literal Sensitif**
   - *Konteks:* Aturan 0 melarang menuliskan email, nomor HP, atau token ke file apa pun termasuk tes.
   - *Keputusan:* Kasus uji email, nomor HP, dan pola token di `tests/test_validate.py` dirakit secara dinamis di dalam `TemporaryDirectory()` menggunakan penggabungan string saat runtime tes.

8. **Halaman Statis yang Bersifat Placeholder Awal**
   - *Keputusan:* `content/organisasi/tentang.md` diberi `extra.placeholder = true` karena teks profil organisasi resmi harus diisi oleh admin dan tidak ada di paket desain. Halaman panduan, untuk-penulis, dan ruang-penulis berisi microcopy UI lengkap sesuai desain.

9. **Tautan Sosmed Footer Saat URL Belum Diisi Admin**
   - *Keputusan:* `config.toml [extra]` menyimpan handle dari desain (`@hipmmast.unpatti`, `HIPMMAST Cab. Unpatti Ambon`, `Sekretariat HIPMMAST, Ambon`) dengan komentar `# from design, admin must confirm`. Ikon sosmed mengarah ke URL resmi (`https://instagram.com/...`, `https://www.tiktok.com/@...`) atau ke `/organisasi/` apabila `facebook_url` masih kosong, sehingga tidak ada `href="#"` kosong.

10. **Sintaks Komponen Tera 2.4.0 di Zola 0.23.6**
    - *Konteks:* Zola 0.23.6 menggunakan Tera 2.4.0 yang mengganti `{% macro %}` / `{% import %}` menjadi `{% component %}` global (`{{ <nama_komponen arg={val} /> }}`), mengganti `| slice(...)` dan `| concat(...)` menjadi `[start:end]` dan `[...arr, item]`, serta mewajibkan `starting_with(pat="...")` dan me-reserve parameter `body` pada komponen.
    - *Keputusan:* Seluruh template dan komponen (`templates/macros/icons.html`, `templates/macros/ui.html`, `templates/*.html`) ditulis memakai sintaks Tera 2.4.0 resmi yang terverifikasi langsung pada `.tools/zola` v0.23.6.
