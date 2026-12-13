# Panduan Kontribusi — HIPMMAST Media

Terima kasih telah berkontribusi untuk HIPMMAST Media.

## Untuk Penulis Konten

Cara termudah menulis dan mengirim artikel adalah melalui halaman editor `/admin/` dengan akun GitHub dan Fine-Grained Personal Access Token. Lihat [docs/panduan-author.md](docs/panduan-author.md) dan [docs/panduan-token.md](docs/panduan-token.md).

Aturan singkat konten:
- Satu artikel berada di folder `content/artikel/<slug>/index.md`.
- Gambar sampul diletakkan di folder yang sama, berukuran maksimal **500 KB**, dan wajib memiliki `cover_alt`.
- Gunakan kategori dari daftar resmi di `config.toml` (`berita`, `kampus`, `budaya`, `beasiswa`, `opini`).
- **Dilarang** mencantumkan alamat email, nomor telepon, alamat pribadi, atau token apa pun ke dalam konten.

## Untuk Pengembang & Admin

Setelah mengubah kode, template, atau skrip, jalankan pemeriksaan lengkap sebelum membuat commit:

```bash
make check
```

Seluruh Pull Request wajib melewati status check `validate` sebelum dapat digabungkan ke `main`.
