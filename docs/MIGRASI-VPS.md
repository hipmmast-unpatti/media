# Panduan Migrasi ke VPS — HIPMMAST Media

Arsitektur HIPMMAST Media dirancang agar **tidak bergantung pada GitHub Pages atau URL-nya**. Seluruh URL internal dibangun melalui `get_url()` di Zola dengan `--base-url` saat build.

## 1. Apa yang Berubah Saat Pindah ke VPS

- **Target deploy:** Alih-alih mengunggah ke GitHub Pages, artefak hasil `zola build` (direktori `public/`) disalin ke VPS (misalnya lewat `rsync`, `scp`, atau workflow GitHub Actions ke server Anda).
- **`SITE_BASE_URL`:** Bangun situs dengan URL domain VPS Anda:
  ```bash
  make setup
  make admin-config
  SITE_BASE_URL="https://media.organisasi.example/" make build
  ```
- **Web server (Nginx / Caddy):** Anda menyajikan file statis dari `public/`. Contoh konfigurasi minimal:
  - **Caddy:**
    ```caddyfile
    media.organisasi.example {
        root * /var/www/hipmmast-media/public
        file_server
        encode gzip zstd
        handle_errors {
            rewrite * /404.html
            file_server
        }
    }
    ```
  - **Nginx:**
    ```nginx
    server {
        listen 443 ssl http2;
        server_name media.organisasi.example;
        root /var/www/hipmmast-media/public;
        index index.html;
        error_page 404 /404.html;

        location / {
            try_files $uri $uri/ =404;
        }
        location ~* \.(woff2|css|js)$ {
            expires 7d;
            add_header Cache-Control "public";
        }
    }
    ```
- **Jadwal harian agenda:** Anda dapat tetap memicu rebuild di GitHub Actions pada `00:00 WIT` lalu mengirim hasil build ke VPS, atau menjalankan cron lokal di VPS yang menarik `main` dan menjalankan `make build`.

## 2. Apa yang Tetap Sama

- Seluruh file konten Markdown + TOML (`content/`), template Tera (`templates/`), CSS (`static/css/`), skrip validasi (`scripts/`), dan unit test tetap **100% identik**.
- **Sveltia CMS (`/admin/` untuk pemilik/admin dan `/tulis/<author_id>/` untuk penulis) tetap berfungsi tanpa server backend tambahan**: karena Sveltia CMS berjalan murni di browser penulis dan berbicara langsung ke API GitHub (`api.github.com`), proses menulis, PR, tinjauan admin, dan validasi CI di GitHub tetap berjalan persis sama meski situs statisnya disajikan dari VPS.
- Pastikan VPS menyajikan situs lewat **HTTPS** (misalnya Let's Encrypt / Caddy otomatis) karena Sveltia CMS mewajibkan konteks aman HTTPS.
