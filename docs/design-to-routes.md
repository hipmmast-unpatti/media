# Pemetaan Desain Stitch ke Rute & Template

Setiap folder layar di `design/stitch/stitch_hipmmast_media_mobile_home/` dipetakan ke template Tera, rute Zola, dan profil fixture yang menampilkannya.

| Folder Desain Stitch | Template | Rute | Kondisi / Profil Fixture |
| --- | --- | --- | --- |
| `hipmmast_media_beranda` | `templates/index.html` | `/` | `full` (ada sorotan & artikel terbaru) |
| `hipmmast_media_beranda_satu_artikel` | `templates/index.html` | `/` | `one` (tepat 1 artikel) |
| `hipmmast_media_beranda_belum_ada_artikel` | `templates/index.html` | `/` | `empty` dan konten asli awal |
| `hipmmast_media_beranda_artikel_tersimpan` | `templates/index.html` | `/` | `full` + `hm.bookmarks.v1` terisi |
| `hipmmast_media_beranda_artikel_tersimpan_kosong` | `templates/tersimpan.html` & `index.html` | `/tersimpan/` & `/` | `hm.bookmarks.v1` kosong / tanpa JS |
| `hipmmast_media_beranda_organisasi` | `templates/organisasi.html` | `/organisasi/` | Semua profil |
| `hipmmast_media_detail_artikel_ringkas` | `templates/artikel.html` | `/artikel/<slug>/` | `one` / `full` (artikel ringkas) |
| `hipmmast_media_detail_artikel_scrolled` | `templates/artikel.html` | `/artikel/<slug>/` | `full` (artikel panjang, penulis lengkap) |
| `hipmmast_media_detail_artikel_scrolled_redaksi` | `templates/artikel.html` | `/artikel/<slug>/` | `full` (artikel oleh `redaksi`) |
| `hipmmast_media_detail_artikel_scrolled_tanpa_tautan` | `templates/artikel.html` | `/artikel/<slug>/` | `full` (artikel oleh penulis tanpa bio/kontak) |
| `hipmmast_media_kategori_kosong` | `templates/kategori/single.html` & `templates/kategori/list.html` | `/kategori/<slug>/` & `/kategori/` | `one` (menampilkan kategori kosong di `/kategori/` + cabang kosong di `single.html`; Zola tidak membangkitkan halaman term tanpa artikel) |
| `hipmmast_media_panduan_penulis` | `templates/panduan_penulis.html` | `/panduan-penulis/` | Semua profil |
| `hipmmast_media_profil_penulis` | `templates/penulis.html` | `/penulis/<author_id>/` | `full` (penulis lengkap, >=5 artikel) |
| `hipmmast_media_profil_penulis_hanya_satu_kontak` | `templates/penulis.html` | `/penulis/<author_id>/` | `full` (penulis dengan 1 kontak) |
| `hipmmast_media_profil_penulis_kosong` | `templates/penulis.html` | `/penulis/<author_id>/` | `full` (penulis dengan 0 artikel) |
| `hipmmast_media_profil_penulis_redaksi` | `templates/penulis.html` | `/penulis/redaksi/` | `full` & `empty` |
| `hipmmast_media_profil_penulis_satu_artikel` | `templates/penulis.html` | `/penulis/<author_id>/` | `full` / `one` (penulis dengan 1 artikel) |
| `hipmmast_media_profil_penulis_tanpa_bio_kontak` | `templates/penulis.html` | `/penulis/<author_id>/` | `full` (penulis tanpa bio & kontak) |
| `hipmmast_media_ruang_penulis_mulai` | `templates/ruang_penulis.html` | `/ruang-penulis/#mulai` | Semua profil |
| `hipmmast_media_ruang_penulis_tulisanku_ada_tulisan` | `templates/ruang_penulis.html` | `/ruang-penulis/#tulisanku` | `full` + penulis terpilih punya tulisan |
| `hipmmast_media_ruang_penulis_tulisanku_belum_ada_tulisan` | `templates/ruang_penulis.html` | `/ruang-penulis/#tulisanku` | `full` + penulis terpilih 0 tulisan |
| `hipmmast_media_ruang_penulis_tulisanku_belum_pilih_nama` | `templates/ruang_penulis.html` | `/ruang-penulis/#tulisanku` | `hm.author.v1` belum dipilih |
| `hipmmast_media_ruang_penulis_tulisanku_pilih_nama` | `templates/ruang_penulis.html` | `/ruang-penulis/#tulisanku` | Pemilih nama penulis di Ruang Penulis |
| `hipmmast_media_untuk_penulis` | `templates/untuk_penulis.html` | `/untuk-penulis/` | Semua profil |
| `organisasi_agenda` | `templates/agenda_list.html` | `/organisasi/agenda/` | `full` (agenda mendatang & lampau) |
| `organisasi_agenda_kosong` | `templates/agenda_list.html` | `/organisasi/agenda/` | `empty` dan konten asli awal |
| `organisasi_pengumuman` | `templates/pengumuman_list.html` | `/organisasi/pengumuman/` | `full` (pengumuman disematkan & biasa) |
| `organisasi_pengumuman_kosong` | `templates/pengumuman_list.html` | `/organisasi/pengumuman/` | `empty` dan konten asli awal |

Rute tambahan dari kontrak (tanpa layar khusus di zip):
- `/artikel/` (`templates/artikel_list.html`) — indeks seluruh artikel berpaginasi ("Lihat semua artikel").
- `/kategori/` (`templates/kategori/list.html`) — daftar semua kategori.
- `/penulis/` (`templates/penulis_list.html`) — daftar semua penulis.
- `/organisasi/tentang/` (`templates/tentang.html`) — profil organisasi (placeholder awal hingga diisi admin).
- `/404.html` (`templates/404.html`) — halaman tidak ditemukan.
