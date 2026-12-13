# Progress Build HIPMMAST Media

| Fase | Status | Bukti / Catatan |
| --- | --- | --- |
| B0 Init | DONE | Commit `c776b59`; `.tools/` (Zola 0.23.6, Tailwind 3.4.19, actionlint 1.7.12), `Makefile`, `tools.versions` terverifikasi |
| B1 Feasibility & Config | DONE | Commit `6e5c5bc`; `docs/CMS-FEASIBILITY.md` (Mode A), `config.toml`, `static/admin/index.html`, `scripts/fetch_cms.py --verify` lulus |
| B2 Validators & Tests | DONE | Commit `f5639ca`; `scripts/validate.py`, `scripts/check_pr_rules.py`, `scripts/check_no_prototype.py`, 10/10 unit tests lulus |
| B3 Workflows | DONE | Commit `f79ae49`; `.github/workflows/{validate,deploy}.yml` lulus `actionlint` tanpa warning |
| B4 Governance | DONE | Commit `ac4b782`; `CODEOWNERS`, PR template, issue template `hapus-permanen.yml`, `SECURITY.md`, `CONTRIBUTING.md` |
| B5 Docs & Setup Script | DONE | Commit `b369f13`; seluruh panduan di `docs/`, `DECISIONS.md`, `scripts/setup_github.sh` |
| B6 Fixtures | DONE | `scripts/make_fixtures.py` menghasilkan profil `empty`, `one`, `full`; seluruh profil lulus `scripts/validate.py --root` dan `check_no_prototype.py` |
| F1 Tokens & Assets | DONE | `tailwind.config.js`, `static/css/input.css`, `static/css/app.css` terkompilasi (`make css`), 4 font WOFF2 self-hosted di `static/fonts/`, 39 ikon inline SVG di `templates/macros/icons.html` |
| F2 Base Layout & Macros | DONE | `templates/base.html` dan `templates/macros/{icons,ui}.html` (komponen Tera 2.4.0) |
| F3 Page Templates | PARTIAL | Kompilasi `zola build` lulus pada konten nyata (4 halaman, 9 seksi), `empty` (4 halaman), `one` (6 halaman), `full` (42 halaman), dan subpath `/sub/` (42 halaman). Masih perlu perbaikan tautan `category_nav` saat taksonomi kosong (profil `empty`), `favicon.svg`/`og-default.png` (Langkah 5), serta `--force` di `Makefile` |
| F4 Client-Side JS | NOT STARTED | Belum dikerjakan (`static/js/` belum ada) |
| F5 Integration & Checks | NOT STARTED | Belum dikerjakan (`scripts/check_output.py` belum ada) |
