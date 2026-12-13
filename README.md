# HIPMMAST Media

Platform berita, artikel, dan informasi organisasi mahasiswa **HIPMMAST Cab. Unpatti Ambon**.
Dibangun sebagai situs statis menggunakan [Zola](https://www.getzola.org/), Tailwind CSS (standalone CLI), dan Sveltia CMS yang dihosting secara mandiri: `/admin/` untuk pemilik/admin dan `/tulis/<author_id>/` untuk masing-masing penulis, dengan alur tinjauan berbasis Pull Request di GitHub.

## Prasyarat Lokal

- Python 3.12+ (hanya stdlib, tanpa `pip`)
- `curl`, `git`, `make`
- Tidak memerlukan Node.js atau `npm`

## Perintah Cepat

```bash
make setup        # Unduh binary Zola, Tailwind CLI, dan Sveltia CMS ke .tools/ dan static/admin/
make admin-config # Hasilkan /admin/config.yml dan /tulis/<author_id>/ dari content/penulis/
make serve        # Jalankan server lokal dengan konten asli (kondisi awal kosong)
make serve-demo   # Jalankan server lokal dengan konten uji sintetik (profil full)
make check        # Jalankan seluruh validasi, unit test, build, dan pemeriksaan output
make release-check # Periksa kesiapan rilis produksi
```

Lihat [docs/SETUP-MANUAL.md](docs/SETUP-MANUAL.md) untuk langkah konfigurasi GitHub oleh admin, dan [REPORT.md](REPORT.md) untuk ringkasan implementasi.
