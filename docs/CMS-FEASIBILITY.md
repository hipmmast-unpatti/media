# Sveltia CMS Feasibility Check (Phase B1)

Dokumen ini mencatat hasil verifikasi teknis terhadap **Sveltia CMS v5.7.5** (`@sveltia/cms`) berdasarkan dokumentasi resmi (`https://sveltiacms.app/docs`) dan paket npm resmi (`registry.npmjs.org/@sveltia/cms`) sebelum implementasi CMS.

## Keputusan Mode

- **Mode yang dipilih: MODE A (`publish_mode: editorial_workflow`)**
- **Alasan:** Sveltia CMS mendukung `editorial_workflow` secara penuh pada backend `github` **dan** mendukung login GitHub tanpa server/OAuth proxy melalui **Personal Access Token (`auth_methods: [token]`)**. Setiap tulisan atau perubahan yang disimpan penulis membuat branch `cms/<collection>/<slug>` dan membuka Pull Request ke `main` untuk ditinjau dan disetujui admin melalui GitHub.

---

## Ringkasan Verifikasi 5.1 (a)–(d)

### (a) Cara Login ke Backend GitHub Tanpa Server / OAuth Proxy

| Metode | Dukungan | Bekerja Tanpa Server / OAuth Proxy? | Referensi Dokumentasi |
| --- | --- | --- | --- |
| **Access Token (`auth_methods: [token]`)** | Didukung penuh | **Ya** (token disimpan di `localStorage` browser, CMS berkomunikasi langsung ke `api.github.com`) | https://sveltiacms.app/docs/backends/github#access-token |
| **Local Repository Workflow** | Didukung penuh (browser Chromium via File System Access API) | **Ya** (untuk pengembangan lokal tanpa remote; opsi `local_backend` lama diabaikan) | https://sveltiacms.app/docs/workflows/local |
| **PKCE Authorization** | **Belum diimplementasikan** (menunggu dukungan SPA PKCE dari GitHub, issue `github/roadmap#1153` ditunda) | Tidak tersedia | https://sveltiacms.app/docs/backends/github#pkce-authorization |
| **Authorization Code Flow** (`base_url`, Sveltia CMS Authenticator, Additions, Netlify) | Didukung dengan worker/server eksternal | **Tidak** (membutuhkan server/Cloudflare Worker OAuth proxy yang dilarang arsitektur) | https://sveltiacms.app/docs/backends/github#authorization-code-flow |

**Konfigurasi backend yang dipakai:**
```yaml
backend:
  name: github
  repo: [GITHUB_OWNER]/hipmmast-media
  branch: main
  auth_methods:
    - token
```
Dokumentasi opsi `auth_methods`: https://sveltiacms.app/docs/backends#authentication-methods (tersedia juga di `package/types/public.d.ts`).

**Kebutuhan izin Fine-Grained Personal Access Token (GitHub):**
- Scope repositori tunggal: `[GITHUB_OWNER]/hipmmast-media`
- Repository permissions:
  - **Contents**: `Read and write`
  - **Pull requests**: `Read and write`
  - **Metadata**: `Read-only` (otomatis ditambahkan GitHub)
- Catatan organisasi GitHub (`https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens`): agar fine-grained PAT dapat mengakses repositori milik organisasi, repositori harus berada di bawah GitHub Organization yang mengizinkan fine-grained PAT; secara bawaan kebijakan *"Require administrator approval"* mewajibkan pemilik organisasi menyetujui permintaan token anggota sebelum token mendapat akses tulis.

---

### (b) Dukungan `editorial_workflow` pada Backend GitHub

- **Status:** **Didukung penuh.**
- **Kunci konfigurasi:** `publish_mode: editorial_workflow` (tingkat root, atau per koleksi).
- **Mekanisme GitHub:**
  - Menyimpan draf baru membuat branch `cms/<collection>/<slug>` dari `main` dan membuka PR.
  - Mengubah status di papan Editorial Workflow memperbarui label PR (`draft`, `pending_review`, `pending_publish`); memindah ke *Ready* memberi approval pada PR.
  - Menerbitkan (*Publish*) menggabungkan (*merge*) PR ke `main` dan menghapus branch.
  - Membuang (*Discard*) menutup PR tanpa merge dan menghapus branch.
- **Referensi:** https://sveltiacms.app/docs/workflows/editorial

**Keterbatasan yang wajib diketahui:**
1. GitHub API tidak menginformasikan apakah seorang pengguna berhak melakukan merge pada branch yang dilindungi, sehingga tombol *Publish* tetap muncul di UI CMS bagi penulis; GitHub akan menolak merge jika proteksi branch `main` aktif (wajib 1 approval dari `CODEOWNERS` dan status check `validate`).
2. Setiap penulis membutuhkan akun GitHub dengan peran kolaborator **Write** pada repositori agar bisa membuat branch `cms/...` dan membuka PR.
3. Penghapusan artikel terbit tidak dilakukan lewat hapus file oleh penulis biasa (diblokir `scripts/check_pr_rules.py` di CI); penulis menggunakan toggle `draft = true` ("Tarik dari publik"), atau mengajukan issue `.github/ISSUE_TEMPLATE/hapus-permanen.yml`.

---

### (c) Dukungan Fitur Spesifik Proyek

| Fitur | Status | Kunci Konfigurasi & Nilai | Referensi Dokumentasi |
| --- | --- | --- | --- |
| Format TOML Front Matter | **Didukung** | `format: toml-frontmatter`, `extension: md` | https://sveltiacms.app/docs/collections/entries/formats & https://sveltiacms.app/docs/frameworks/zola |
| Nested Objects (`[taxonomies]`, `[extra]`) | **Didukung** | `widget: object` dengan sub-`fields` | https://sveltiacms.app/docs/fields/object |
| Page-Bundle Layout (`<slug>/index.md` + media sefolder) | **Didukung** | `path: "{{slug}}/index"`, `media_folder: ""`, `public_folder: ""` | https://sveltiacms.app/docs/collections/entries/slugs & https://sveltiacms.app/docs/media/internal#using-entry-relative-folders |
| Select `multiple` + `min` / `max` | **Didukung** | `widget: select`, `multiple: true`, `min: 1`, `max: 1` (menghasilkan array TOML `kategori = ["kampus"]` untuk taksonomi Zola) | https://sveltiacms.app/docs/fields/select |
| UI Locale `"id"` | **Didukung sebagian (lihat catatan CDN)** | Sveltia memiliki terjemahan bahasa Indonesia (`id`) dan bawaan `locale: auto` membaca `navigator.language` (dapat dipilih juga di preferensi pengguna). Namun bundel single-file `dist/sveltia-cms.js` memuat file terjemahan non-Inggris dari `unpkg.com` jika tidak dibundel via Vite/npm. | https://sveltiacms.app/docs/releases#cdn-or-npm-package & https://sveltiacms.app/docs/security#setting-up-content-security-policy |
| Batas Ukuran Gambar & Konversi ke WebP | **Didukung** | `media_libraries.default.config.max_file_size: 512000` dan `transformations.raster_image: { format: webp, quality: 85, width: 1600, height: 1600 }` | https://sveltiacms.app/docs/media/internal |
| Hidden / Conditional Fields | **Hidden didukung; Conditional field umum tidak ada** | `widget: hidden` (hanya `name`, `widget`, `default`, `i18n`; jangan gunakan `null` di TOML). Visibilitas bersyarat per nilai field lain tidak tersedia secara umum (`object` `types` mendukung varian tipe). Field `editor_pick` ditampilkan dengan hint *"Hanya admin"* dan dijaga oleh CI `scripts/check_pr_rules.py`. | https://sveltiacms.app/docs/fields/hidden & https://sveltiacms.app/docs/fields |
| Deep Link ke Entri (URL Hash Route) | **Didukung** | Format route: `#/collections/<collection>/entries/<subpath>` dan `#/collections/<collection>/new` (terverifikasi pada router di `dist/sveltia-cms.js`) | `dist/sveltia-cms.js` router regex `/collections/(?<collectionName>[^/]+)(?:/(?<routeType>new\|entries\|filter))?(?:/(?<subPath>.+?))?` |

---

### (d) Distribusi Terpin (`@sveltia/cms`)

- **Paket npm:** `@sveltia/cms` versi **`5.7.5`**
- **URL Tarball:** `https://registry.npmjs.org/@sveltia/cms/-/cms-5.7.5.tgz`
- **Integrity Hash (dari npm registry):**
  `sha512-U7MVDtRkJV7jrwOsT/jXNkq17GwsbHzaXjgaYx4BlxoTxNAY8H+RIB58IMk15Yws73toBRfe4szE8iThdXUlgQ==`
- **File Distribusi yang Diekstrak ke `static/admin/` (git-ignored):**
  - `package/dist/sveltia-cms.js` → `static/admin/sveltia-cms.js`
  - `package/dist/chunks/**` (tanpa `.map`) → `static/admin/chunks/`
  *(Sesuai dokumentasi `docs/releases.md`, `dist/chunks/` memuat modul on-demand termasuk `toml.js`, `workflow.js`, dan `fs.js`, sehingga harus disalin berdampingan dengan `sveltia-cms.js` agar tidak jatuh ke CDN UNPKG.)*
- **Referensi:** https://sveltiacms.app/docs/releases#cdn-or-npm-package

---

## Catatan CSP & Pengujian yang Tidak Dapat Dilakukan Otomatis

- Sesuai `docs/security.md`, `dist/sveltia-cms.js` tetap dapat meminta aset tambahan tertentu (seperti terjemahan UI `id` atau pustaka sekunder) dari `unpkg.com` dan font dari `cdn.jsdelivr.net` apabila tidak dibundel ulang dengan Node/Vite. Karena itu, CSP pada `static/admin/index.html` mendokumentasikan setiap host secara eksplisit, dan dapat diperketat setelah pengujian browser manusia.
- **Belum diuji secara langsung (wajib diuji manusia di `docs/SETUP-MANUAL.md`):**
  1. Login langsung ke GitHub dengan Fine-Grained PAT pada `/admin/`.
  2. Pemuatan seluruh chunk & CSP di browser nyata (tidak ada browser/token GitHub dalam lingkungan build otomatis ini).
  3. Alur pembuatan draf, perubahan status, dan merge PR dari Sveltia CMS ke repositori GitHub nyata.
