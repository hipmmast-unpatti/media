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
| F3 Page Templates | DONE | Seluruh template halaman & varian state terkompilasi dan diverifikasi pada konten nyata, `empty`, `one`, `full`, dan subpath `/sub/` (perbaikan tautan `category_nav` kosong dan URL pagination) |
| F4 Client-Side JS | DONE | 6 modul ES vanilla di `static/js/` (`bookmarks.js`, `saved.js`, `share.js`, `progress.js`, `author-space.js`, `checklist.js`), `make css` diperbarui (6,7 KB gzipped), dan `tests/test_static_js.py` lulus (13/13 unit tests) |
| F5 Integration & Checks | DONE | `scripts/check_output.py`, `tests/test_check_output.py`, `Makefile` (`--force`), `static/favicon.svg`, `static/og-default.png`, `docs/design-to-routes.md`, `docs/frontend-contract.md`; `make check` lulus di konten nyata + `empty`, `one`, `full`, dan subpath `/sub/` |
| M1 CMS Split & Sorotan | DONE | `/admin/` pemilik dan `/tulis/<author_id>/` per penulis dihasilkan `scripts/gen_admin_config.py`; `data/sorotan.toml` menggantikan `extra.editor_pick`; `scripts/check_pr_rules.py` mengikat `author_id` ke `github_login`; `validate.yml` menjalankan aturan PR dari checkout BASE; `make check` lulus dengan 30/30 unit test dan seluruh build profil + subpath |
