# Laporan Akhir Build — HIPMMAST Media

Ringkasan lengkap hasil pembangunan situs web statis **HIPMMAST Media** sesuai `BRIEF.md`.

---

## 1. Ringkasan Pembangunan per Fase

| Fase | Status | Ringkasan Hasil |
| --- | --- | --- |
| **B0 Init** | DONE | Inisialisasi repo Git (`main`), `.gitignore`, `Makefile`, `tools.versions` (Zola `0.23.6`, Tailwind CSS `3.4.19`, Sveltia CMS `5.7.5`, actionlint `1.7.12`), ekstraksi desain acuan ke `design/stitch/`. |
| **B1 Feasibility & Config** | DONE | Verifikasi teknis Sveltia CMS v5.7.5 di `docs/CMS-FEASIBILITY.md` (Mode A), `config.toml`, `scripts/fetch_cms.py`, `scripts/gen_admin_config.py`, `static/admin/index.html`, konten awal (`content/penulis/redaksi.md` dan `_index.md` tiap seksi), `templates/robots.txt`, `templates/sitemap.xml`. |
| **B2 Validators & Tests** | DONE | `scripts/validate.py` (standar + `--release` + `--root`), `scripts/check_pr_rules.py`, `scripts/check_no_prototype.py`, `design/prototype-denylist.txt`, fixture valid/invalid, unit tests di `tests/`. |
| **B3 Workflows** | DONE | `.github/workflows/validate.yml` (job `validate`, `pull_request`, permissions read-only) dan `.github/workflows/deploy.yml` (push `main`, `workflow_dispatch`, cron `0 15 * * *` / 00:00 WIT), seluruh action dipin 40-char commit SHA. |
| **B4 Governance** | DONE | `.github/CODEOWNERS`, `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/hapus-permanen.yml` & `config.yml`, `SECURITY.md`, `CONTRIBUTING.md`. |
| **B5 Docs & Setup Script** | DONE | Dokumentasi operasional & teknis (`docs/panduan-author.md`, `docs/panduan-admin.md`, `docs/panduan-token.md`, `docs/SETUP-MANUAL.md`, `docs/content-model.md`, `docs/frontend-contract.md`, `docs/design-to-routes.md`, `docs/COPY-CHANGES.md`, `docs/MIGRASI-VPS.md`), `DECISIONS.md`, `scripts/setup_github.sh`. |
| **B6 Fixtures** | DONE | `scripts/make_fixtures.py` dengan profil sintetis `empty`, `one`, `full` (beserta gambar PNG sampul sintetis via `zlib`/`struct`). |
| **F1 Tokens & Assets** | DONE | `tailwind.config.js`, `static/css/input.css`, `static/css/app.css` (minified, ~6,7 KB gzipped), 4 font WOFF2 self-hosted di `static/fonts/`, ikon inline SVG di `templates/macros/icons.html`. |
| **F2 Base Layout & Macros** | DONE | `templates/base.html`, komponen Tera 2.4.0 di `templates/macros/ui.html` (kartu artikel, chip kategori, byline, pagination, empty state, tanggal Indonesia, menit baca, `#article-index`). |
| **F3 Page Templates** | DONE | Seluruh template halaman (`index`, `artikel`, `artikel_list`, `kategori/{list,single}`, `penulis`, `penulis_list`, `organisasi`, `agenda`, `agenda_list`, `pengumuman`, `pengumuman_list`, `tentang`, `untuk_penulis`, `panduan_penulis`, `ruang_penulis`, `tersimpan`, `404`), ditambah `static/favicon.svg` & `static/og-default.png`. |
| **F4 Client-Side JS** | DONE | 6 modul ES vanilla di `static/js/` (`bookmarks.js`, `saved.js`, `share.js`, `progress.js`, `author-space.js`, `checklist.js`), `try/catch` untuk `localStorage`, DOM dibangun via `createElement`/`textContent` tanpa `innerHTML`, `tests/test_static_js.py`. |
| **F5 Integration & Checks** | DONE | `scripts/check_output.py`, `tests/test_check_output.py`, target `make check` terintegrasi (konten nyata, `empty`, `one`, `full`, dan subpath `/sub/`), pembaruan `docs/design-to-routes.md` & `docs/frontend-contract.md`. |

---

## 2. Perintah yang Dapat Dijalankan Sekarang

```bash
make setup          # Mengunduh perkakas (.tools/) & Sveltia CMS (static/admin/) + verifikasi hash
make check          # Validasi lengkap: admin-config, validate, unit tests, prototype check, hash CMS, CSS, build nyata + empty/one/full/subpath + check_output
make serve          # Menjalankan server lokal dengan konten nyata (launch state kosong)
make serve-demo     # Menjalankan server lokal dengan profil fixture 'full' (demo)
make build          # Membangun situs konten nyata ke public/ (gunakan SITE_BASE_URL=... bila perlu)
make release-check  # Gerbang rilis produksi (GAGAL saat ini sampai placeholder diisi admin)
```

---

## 3. Verifikasi Definition of Done (Section 10 `BRIEF.md`)

| # | Kriteria DoD | Status | Bukti Perintah & Hasil |
| --- | --- | --- | --- |
| 1 | `make setup && make check` lulus | **PASS** | `make setup` mengunduh/memverifikasi `.tools/` dan Sveltia CMS v5.7.5; `make check` lulus 100%: `validate.py` OK, 16/16 unit tests OK, `check_no_prototype.py` 0 hits, `fetch_cms.py --verify` OK, CSS up-to-date, `zola build` & `check_output.py` OK untuk konten nyata, `empty`, `one`, `full`, dan subpath `/sub/`. |
| 2 | `make serve` (konten nyata) & `make serve-demo` (full), seluruh rute & state variant terjangkau | **PARTIAL (Build terverifikasi; server interaktif tidak dijalankan)** | Build konten nyata (`public/`, 4 halaman & 9 seksi) dan profil `empty` (4 halaman), `one` (6 halaman), `full` (42 halaman) lulus `check_output.py`; seluruh 28 folder layar Stitch dipetakan di `docs/design-to-routes.md`. Catatan: `zola serve` tidak dijalankan sebagai daemon dan perilaku client-side JS tidak diuji di browser nyata. |
| 3 | Sub-path build lulus `check_output.py` | **PASS** | `.build-subpath/public` dibangun dengan `--base-url https://example.test/sub/` (42 halaman, 9 seksi) dan lulus `python3 scripts/check_output.py --dir .build-subpath/public --base-url https://example.test/sub/` tanpa `127.0.0.1` bocor maupun path keluar dari `/sub/`. |
| 4 | `validate.py` lulus di konten nyata & fixture; seluruh invalid fixture ditolak dengan pesan Indonesia; `check_pr_rules` & `check_no_prototype` lulus | **PASS** | `python3 scripts/validate.py` (OK), `python3 scripts/validate.py --root fixtures/dev-content/{empty,one,full}` (OK pada ketiganya), dan `python3 -m unittest discover -s tests -v` menjalankan 16 test (`test_validate`, `test_pr_rules`, `test_no_prototype`, `test_static_js`, `test_check_output`) — `Ran 16 tests ... OK`. |
| 5 | `check_no_prototype.py` menemukan 0 string prototipe di luar `design/` & `_input/` | **PASS** | `python3 scripts/check_no_prototype.py` -> `OK: 0 konten prototipe ditemukan (40 entri denylist diperiksa).` Pencarian `lh3.googleusercontent.com` di luar `design/` dan `_input/` hanya menemukan penyebutan dokumentasi di `BRIEF.md`. |
| 6 | `make release-check` GAGAL sekarang dengan daftar jelas | **PASS (Gagal sesuai rancangan)** | `make release-check` keluar dengan kode `2` dan mencetak 3 error jelas: `content/organisasi/tentang.md` (`extra.placeholder = true`), `config.toml` (`extra.github_owner = "[GITHUB_OWNER]"`), dan `config.toml` (`extra.admin_logins = []`). *(Kondisi lulus setelah diisi admin belum diuji pada repo nyata, namun diuji oleh `test_valid_fixture_passes_standard_and_release`.)* |
| 7 | Workflow valid secara sintaks | **PASS** | `.tools/actionlint -color=false .github/workflows/validate.yml .github/workflows/deploy.yml` keluar dengan kode `0` tanpa warning/error (`ACTIONLINT_OK`). |
| 8 | `/admin/` terbangun (`index.html`, bundle terverifikasi hash, `config.yml`) | **PASS (Static/hash; live login & CSP belum diuji browser)** | `static/admin/index.html`, `static/admin/sveltia-cms.js`, `static/admin/chunks/`, dan `static/admin/config.yml` ada; `fetch_cms.py --verify` lulus (`sha512-...`); `git check-ignore` mengonfirmasi bundle & `config.yml` ter-ignore Git. |
| 9 | Tidak ada file di luar direktori proyek yang dibuat/diubah | **PASS** | Seluruh perintah berjalan di `/home/ubuntu/media`; tidak menyentuh `/home/dev/Public` atau path luar proyek; `design/` dan `_input/` tidak diubah. |
| 10 | `git log` memiliki commit per unit kerja & working tree bersih | **PASS** | Setiap fase B0–B6, F1–F5 memiliki commit terpisah; dicek ulang dengan `git status` bersih setelah commit akhir. |

---

## 4. Mode Sveltia CMS yang Dipilih & Keterbatasan

- **Mode yang dipilih:** **MODE A** (`publish_mode: editorial_workflow` dengan `backend.name: github`, `backend.branch: main`, `backend.auth_methods: [token]`).
- **Alasan:** Sveltia CMS v5.7.5 mendukung `editorial_workflow` penuh dan login tanpa OAuth proxy menggunakan Fine-Grained Personal Access Token (`auth_methods: [token]`). PKCE untuk GitHub belum tersedia di Sveltia CMS v5.7.5.
- **Keterbatasan nyata Mode A:**
  1. Setiap penulis wajib memiliki akun GitHub dengan akses kolaborator **Write** di repositori publik serta **Fine-Grained PAT** (`Contents: R/W`, `Pull requests: R/W`). Pada organisasi GitHub, pemilik organisasi harus menyetujui permintaan PAT bila kebijakan *Require administrator approval* aktif.
  2. GitHub API tidak mengekspos izin merge branch yang dilindungi ke klien CMS, sehingga tombol *Publish* tetap terlihat di UI CMS bagi penulis biasa — GitHub menolak merge jika proteksi branch `main` aktif.
  3. Penulis biasa tidak dapat menghapus file artikel terbit (`scripts/check_pr_rules.py` memblokir); penghapusan sementara memakai `draft = true` (*Tarik dari publik*) dan hapus permanen melalui issue template `.github/ISSUE_TEMPLATE/hapus-permanen.yml` oleh admin (riwayat Git tetap menyimpan versi lama).
  4. Untuk terjemahan UI bahasa Indonesia (`id`) dan font tambahan bawaan Sveltia dist bundle, `static/admin/index.html` mengizinkan `unpkg.com` dan `cdn.jsdelivr.net` di CSP sampai diuji/diperketat oleh manusia.

---

## 5. Daftar "To confirm" (Harus Diisi/Dikonfirmasi Admin Sebelum Rilis)

1. **`config.toml [extra]` — identitas repositori & admin:**
   - `github_owner = "[GITHUB_OWNER]"` → ganti dengan slug organisasi GitHub nyata.
   - `admin_logins = []` → isi dengan daftar username GitHub admin yang berwenang mengatur `editor_pick` dan menghapus artikel.
2. **`.github/CODEOWNERS`:** ganti `@[GITHUB_OWNER]/admins` dengan handle tim admin organisasi yang sebenarnya.
3. **Kontak organisasi di `config.toml [extra]` (disalin dari desain acuan, wajib dikonfirmasi admin):**
   - `instagram = "hipmmast.unpatti"`
   - `tiktok = "hipmmast.unpatti"`
   - `facebook_name = "HIPMMAST Cab. Unpatti Ambon"`
   - `facebook_url = ""` (opsional; tautan footer mengarah ke `/organisasi/` selama kosong)
   - `sekretariat = "Sekretariat HIPMMAST, Ambon"`
4. **Halaman placeholder:** `content/organisasi/tentang.md` (`extra.placeholder = true`) wajib diisi profil resmi organisasi dan diubah menjadi `placeholder = false`.
5. **Dokumentasi yang menyebut `[GITHUB_OWNER]`:** `docs/panduan-token.md` dan `docs/panduan-admin.md` dapat disesuaikan setelah nama organisasi final.

---

## 6. Keputusan Arsitektur

Seluruh keputusan teknis dan alasannya tercatat di `DECISIONS.md`:
1. Mode Sveltia CMS: Mode A (`editorial_workflow` + `auth_methods: [token]`).
2. Ekstraksi Sveltia CMS: `sveltia-cms.js` + `chunks/` di `static/admin/` (git-ignored).
3. Pinning seluruh GitHub Actions dengan commit SHA penuh.
4. Rute `/organisasi/agenda/` dan `/organisasi/pengumuman/` dilayani melalui `content/organisasi/{agenda,pengumuman}.md` yang membaca section `agenda/_index.md` & `pengumuman/_index.md` (Zola 0.23.6 tidak mengizinkan override `path` pada `_index.md`).
5. Ikon self-hosted memakai inline SVG macro (`templates/macros/icons.html`).
6. Format tanggal Indonesia (`"13 Des 2026"`) memakai lookup bulan di `templates/macros/ui.html`.
7. Pengujian PII/rahasia di `tests/test_validate.py` dirakit dinamis dalam direktori temporer.
8. Halaman `content/organisasi/tentang.md` bertanda `extra.placeholder = true`.
9. Tautan Facebook footer fallback ke `/organisasi/` saat `facebook_url` kosong.
10. Seluruh template ditulis dengan sintaks Tera 2.4.0 (`{% component %}` global, `[start:end]`, `[...arr, item]`, `starting_with(pat="...")`) sesuai Zola 0.23.6.

---

## 7. Pemetaan Desain Stitch ke Rute & Template

Tabel pemetaan lengkap seluruh 28 folder desain Stitch dan 5 rute tambahan tersedia di `docs/design-to-routes.md`.

---

## 8. Keterbatasan yang Diketahui & Hal yang Tidak Dapat Diverifikasi Otomatis

### Keterbatasan yang diketahui
- Zola tidak membangkitkan halaman taksonomi `/kategori/<slug>/` untuk kategori yang belum memiliki artikel sama sekali. Oleh karena itu pada profil `empty`, bilah kategori di beranda merender kategori kosong sebagai label non-tautan agar tidak menimbulkan tautan rusak (`404`), dan pada profil `one` kategori kosong diarahkan ke `/kategori/#kat-<slug>`.
- GitHub menonaktifkan workflow terjadwal (`deploy.yml` cron `0 15 * * *` / 00:00 WIT) otomatis setelah ~60 hari tanpa commit baru; admin perlu memicu `workflow_dispatch` bila repositori tidak aktif > 60 hari.

### Hal yang TIDAK dapat diverifikasi tanpa browser nyata atau login GitHub
1. **Login live Sveltia CMS `/admin/` dan alur PR nyata:** belum diuji dengan akun GitHub, Fine-Grained PAT, dan repositori GitHub nyata.
2. **Content-Security-Policy (CSP) pada `/admin/`:** belum diuji di browser nyata terhadap request runtime Sveltia CMS (`api.github.com`, `www.githubstatus.com`, `*.githubusercontent.com`, `unpkg.com`, `cdn.jsdelivr.net`, `blob:`/`data:`).
3. **Perilaku interaktif JavaScript sisi klien di browser nyata:** seluruh 6 modul ES (`bookmarks.js`, `saved.js`, `share.js`, `progress.js`, `author-space.js`, `checklist.js`) diverifikasi lewat inspeksi statis (`tests/test_static_js.py`, `scripts/check_output.py`), tetapi interaksi DOM, `localStorage`, Web Share API, Clipboard API, dan rendering visual CSS pada viewport 390px belum dijalankan di browser nyata (Node/browser test tidak dijalankan sesuai aturan proyek).
4. **Jalannya GitHub Actions di cloud GitHub:** workflow sudah diperiksa dengan `actionlint`, namun eksekusi runner GitHub Actions dan deploy GitHub Pages nyata baru teruji setelah push ke GitHub.

---

## 9. Langkah Manual Manusia

Ikuti daftar lengkap langkah manusia di `docs/SETUP-MANUAL.md` (pembuatan GitHub Organization & repo publik, pengisian placeholder & konfirmasi kontak, proteksi branch `main`, perizinan Fine-Grained PAT di organisasi, serta checklist pengujian CSP & login `/admin/` di browser nyata).
