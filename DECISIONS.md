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
   - *Keputusan:* `config.toml [extra]` menyimpan handle dari desain (`hipmmast_cab_unpatti_ambon`, `Sekretariat HIPMMAST Cab. Unpatti Ambon`) dengan komentar `# from design, admin must confirm`. Ikon sosmed mengarah ke URL resmi (`https://instagram.com/...`, `https://www.tiktok.com/@...`) atau ke `/organisasi/` apabila `facebook_url` masih kosong, sehingga tidak ada `href="#"` dan tidak ada tautan relatif rusak.

10. **Sintaks Komponen Tera 2.4.0 di Zola 0.23.6**
    - *Konteks:* Zola 0.23.6 menggunakan Tera 2.4.0 yang mengganti `{% macro %}` / `{% import %}` menjadi `{% component %}` global (`{{ <nama_komponen arg={val} /> }}`), mengganti `| slice(...)` dan `| concat(...)` menjadi `[start:end]` dan `[...arr, item]`, serta mewajibkan `starting_with(pat="...")` dan me-reserve parameter `body` pada komponen.
    - *Keputusan:* Seluruh template dan komponen (`templates/macros/icons.html`, `templates/macros/ui.html`, `templates/*.html`) ditulis memakai sintaks Tera 2.4.0 resmi yang terverifikasi langsung pada `.tools/zola` v0.23.6.

11. **Pemisahan Entry Point CMS: `/admin/` (Pemilik) dan `/tulis/<author_id>/` (Per Penulis)**
    - *Konteks:* Penulis tidak boleh menyunting koleksi non-artikel atau artikel milik penulis lain, sementara pemilik membutuhkan akses langsung (`simple`) untuk metadata/sorotan dan papan `editorial_workflow` (`create: false`, semua field `readonly: true`, tetap boleh `delete`) untuk meninjau & menerbitkan PR artikel.
    - *Keputusan:* `scripts/gen_admin_config.py` menghasilkan dua jenis konfigurasi: `static/admin/config.yml` (pemilik) dan `static/tulis/<author_id>/{index.html,config.yml}` untuk setiap entri `content/penulis/` ber-role `author`. Semua halaman `/tulis/<author_id>/` berbagi bundel `../../admin/sveltia-cms.js` dan `chunks/` tanpa duplikasi karena `sveltia-cms.js` menyelesaikan path chunk relatif terhadap `document.currentScript.src`. Halaman `/tulis/` tidak ditautkan ke `/admin/`, dan halaman publik tidak pernah menautkan `/admin/`.

12. **Opsi `allow_incomplete_drafts: false` di Dalam Objek `publish_mode`**
    - *Konteks:* Inspeksi fungsi `lN()` pada `static/admin/sveltia-cms.js` v5.7.5 menunjukkan `allow_incomplete_drafts` hanya dibaca dari dalam objek `publish_mode` (`PublishModeOptions`), bukan sebagai kunci tingkat atas koleksi.
    - *Keputusan:* Konfigurasi `/tulis/<author_id>/config.yml` menuliskan `publish_mode: { type: editorial_workflow, allow_incomplete_drafts: false }`.

13. **Pemindahan Sorotan dari `extra.editor_pick` ke `data/sorotan.toml`**
    - *Konteks:* Menyimpan `editor_pick` di front matter artikel membuka celah perubahan langsung oleh penulis atau butuh penguncian per field.
    - *Keputusan:* `extra.editor_pick` dihapus dari skema artikel, validator, template, fixture, dan JS. Daftar sorotan terurut disimpan di `data/sorotan.toml` (`slugs = []`, maks `config.toml` `extra.sorotan_max = 5`) yang hanya dapat disunting pemilik lewat koleksi file `Sorotan` di `/admin/` (`publish_mode: simple`), sementara `artikel` di UI `/tulis/` memakai `widget: string` terkunci untuk `author_id`.

14. **Aturan Catch-All `* @[GITHUB_OWNER]` di `.github/CODEOWNERS`**
    - *Konteks:* Setiap PR (termasuk pengubah workflow atau konten) wajib mendapat persetujuan pemilik repositori karena workflow PR berasal dari cabang PR.
    - *Keputusan:* `.github/CODEOWNERS` disederhanakan menjadi satu aturan catch-all `* @[GITHUB_OWNER]` (placeholder literal dijaga sesuai instruksi tugas, dengan pengingat di `docs/SETUP-MANUAL.md` untuk menggantinya dengan username/tim pemilik nyata sebelum peluncuran).

15. **Perubahan Minimal di Luar Daftar Path Utama (`.gitignore` & `Makefile`)**
    - *Konteks:* `static/tulis/<author_id>/` dihasilkan otomatis oleh `scripts/gen_admin_config.py` (serupa dengan `static/admin/config.yml`), dan build overlay `.build-*` di `Makefile` perlu menyertakan `data/` serta menjalankan `gen_admin_config.py --root` agar profil uji memiliki `data/sorotan.toml` dan `/tulis/<author_id>/` yang cocok.
    - *Keputusan:* Menambahkan `static/tulis/*/` ke `.gitignore` (sambil tetap melacak `static/tulis/template.html` dan `static/tulis/index.html`) serta memperbarui `Makefile` secara minimal untuk menyalin `data/` dan memanggil `gen_admin_config.py --root` di dalam overlay `.build-*`.
