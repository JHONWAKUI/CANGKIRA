# Pengujian CANGKIRA

## 1. Pengujian otomatis

Dijalankan 21 Desember 2026: `cd engine && pytest -v` menghasilkan **15 tes lulus** (±8 detik, SQLite lokal, Supabase Auth ditiru).

| Tes | Kebutuhan | Yang diperiksa |
|---|---|---|
| `test_tanggal_ganda_ditolak` | F2, N5 | Berkas bertanggal ganda ditolak |
| `test_kolom_wajib` | F2 | Kolom Tanggal dan Harga_* wajib |
| `test_harga_negatif_ditolak` | F2 | Harga negatif ditolak |
| `test_strip_menjadi_kosong_dan_dikali_1000` | F2 | "-" menjadi kosong; 41,25 menjadi 41250 |
| `test_kelembapan_di_luar_rentang_ditolak` | F2 | Kelembapan 120 ditolak |
| `test_data_awal_termuat` | F3 | Rentang 2023-01-02 sampai 2026-10-30; 6 komoditas |
| `test_ringkasan_dan_filter` | F3 | Filter musim bekerja |
| `test_skor_poc_desember` | F5 | 12 bulan; tertinggi Desember dengan skor 0,859 |
| `test_wilayah` | F3 | Profil, panen, dan hujan bulanan 12 bulan |
| `test_pengurus_ditolak_impor` | F1 | Pengurus mendapat 403 di impor, tetap boleh baca |
| `test_impor_berkas_ganda_ditolak_api` | F2, N5 | API menjawab 400 |
| `test_impor_ulang_tidak_menggandakan` | F2 | Jumlah baris tetap; riwayat bertambah |
| `test_prakiraan_pdf` | F4, F6 | Job selesai; `low <= yhat <= high`; evaluasi memuat Naive; PDF sah |
| `test_horizon_tidak_sah` | F4 | Horizon 7 dan model tak dikenal ditolak |
| `test_login_dan_peran` | F1, N3 | Tanpa token/token palsu 401; peran bawaan pengurus; admin dari tabel profiles |

Pada tes `test_prakiraan_pdf`, uji mundur dipersingkat (2 titik uji) agar cepat; angka akurasi penuh diukur terpisah di bagian 3.

Kit Big Data: `cd bigdata_kit && pytest tests` menghasilkan **13 tes lulus** (±30 detik), termasuk kesamaan hasil MapReduce dengan pandas.

## 2. Pengujian blackbox (isi saat demo ke mitra)

| ID | Skenario | Langkah | Hasil diharapkan | Hasil aktual | Lulus? |
|---|---|---|---|---|---|
| B1 | Pengurus tidak bisa impor | Masuk sebagai Pengurus | Menu Impor Data dan Evaluasi tidak tampil | (isi) | |
| B2 | Impor berkas valid | Admin unggah `harga.xlsx` | Pesan hijau, riwayat bertambah | (isi) | |
| B3 | Impor tanggal ganda | Unggah berkas dengan dua baris tanggal sama | Ditolak dengan nomor baris | (isi) | |
| B4 | Prakiraan | Prakiraan cabai rawit merah, 12 minggu | Grafik, rentang, tabel 12 baris | (isi) | |
| B5 | Data usang | Lihat semua halaman | Peringatan kuning bila data > 14 hari | (isi) | |
| B6 | Kalender POC | Buka Kalender POC | Desember tertinggi, alasan terbaca | (isi) | |
| B7 | PDF | Unduh PDF | Berkas terbuka, 2 halaman | (isi) | |
| B8 | Ponsel | Buka di lebar 390 px | Menu di bawah, tidak ada gulir mendatar halaman | (isi) | |

Catatan: B1-B8 telah dicoba pembuat kode untuk mode lokal lewat browser otomatis dan tangkapan layar (tampilan desktop dan ponsel, tanpa galat JavaScript); B1 dan peran Supabase diuji lewat tes otomatis, bukan lewat login Supabase sungguhan.

## 3. Pengukuran

**Akurasi** (uji mundur 52 minggu, 11 titik uji per komoditas, rata-rata 6 komoditas, diukur oleh kode):

| Model | MAPE 4 mg | MAPE 12 mg |
|---|---|---|
| Gabungan | 11,2 | 14,4 |
| Ridge | 11,3 | 18,3 |
| Naive | 11,5 | 17,0 |
| GBT | 12,6 | 18,8 |
| Musiman naive | 23,6 | 22,8 |

**Kinerja** (mesin uji, SQLite, 20 permintaan per endpoint): median `/api/summary` 55 ms; `/api/series` 9 ms; `/api/runs/{id}` 2 ms; `/api/poc` 2 ms; `/api/explore` 48 ms. Pelatihan satu komoditas ±13 detik (satu horizon). N1 (< 3 detik) terpenuhi untuk baca data pada mesin ini; belum diukur di server produksi.

## 4. Yang belum diuji

- PostgreSQL/Supabase sungguhan (skema SQL, migrasi, RLS, login). Lihat `PANDUAN_LANGKAH.md` bagian 4 langkah 11.
- Browser selain Chromium; pengguna nyata (UAT).
- Docker Hadoop/Kafka/Mongo untuk kit Big Data.

## 5. Formulir UAT (isi bersama 2-3 pengurus)

| Tugas | Berhasil tanpa bantuan? | Waktu | Komentar |
|---|---|---|---|
| Menemukan harga cabai rawit merah hari ini | | | |
| Membaca prakiraan 12 minggu dan menjelaskan artinya | | | |
| Menyebut bulan terbaik promosi POC | | | |
| Mengunduh PDF | | | |

Pertanyaan: Apakah rentang (bukan satu angka) mudah dipahami? Istilah mana yang membingungkan? Informasi apa yang kurang?

## 6. Templat berita acara kesepakatan desain (minggu 10 ADPL)

> **BERITA ACARA KESEPAKATAN DESAIN PERANGKAT LUNAK**
> Pada hari ......, tanggal ......, bertempat di ......, telah dilakukan presentasi Software Requirements Specification dan Software Design Description sistem **CANGKIRA** oleh ...... (nama tim/NIM) kepada ...... (nama dan jabatan mitra).
> Hal yang disepakati: (1) kebutuhan fungsional F1-F6 dan non-fungsional N1-N5; (2) fitur tidak tercakup: ......; (3) perubahan yang diminta mitra: ......
> Tanda tangan: Mitra ............ · Tim pengembang ............ · Dosen ............
