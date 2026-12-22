# Software Requirements Specification (SRS) · CANGKIRA

Mengikuti struktur ringkas IEEE 830. Versi 1.0 · 21 Desember 2026 · Status: **draf yang perlu divalidasi bersama mitra** (BUMDes/kelompok tani Cangkringan).

## 1. Pendahuluan

**1.1 Tujuan.** Menetapkan kebutuhan sistem CANGKIRA: web untuk memperkirakan harga cabai dan bawang dan memilih bulan promosi POC.
**1.2 Lingkup.** Impor data harga dan cuaca, dashboard dan eksplorasi, prakiraan 4 dan 12 minggu, kalender promosi POC, evaluasi model, profil wilayah, laporan PDF. Di luar lingkup: transaksi jual beli, harga tingkat petani, aplikasi mobile native, prakiraan penjualan POC.
**1.3 Definisi.** MAPE = rata-rata persentase galat absolut. Horizon = jumlah minggu ke depan. POC = pupuk organik cair. PIHPS = Pusat Informasi Harga Pangan Strategis.
**1.4 Pustaka.** Pressman (2001); Langer (2016); Satzinger dkk. (2012); FINECAST (rujukan pola).

## 2. Deskripsi umum

**Perspektif.** Aplikasi web klien-server (React + FastAPI + PostgreSQL/Supabase).
**Pengguna.**

| Aktor | Tugas | Hak |
|---|---|---|
| Admin data | Mengimpor data, melatih model, melihat evaluasi, menghapus prakiraan | Penuh |
| Pengurus BUMDes / kelompok tani | Melihat dashboard, prakiraan, kalender POC, profil wilayah, mengunduh PDF | Baca |

**Asumsi dan batasan.** Data harga bersumber dari pasar (pedagang eceran). Data awal berhenti 30 Oktober 2026. Satuan di berkas mentah ribuan rupiah.

## 3. Kebutuhan

Level: **User** (sudut pandang pengguna), **System** (perilaku sistem), **Software** (rancangan teknis).

### 3.1 Fungsional

| ID | Kebutuhan | Level | Prioritas | Cara uji | Tes otomatis |
|---|---|---|---|---|---|
| F1 | Sistem menyediakan login dengan dua peran; Pengurus tidak boleh mengakses impor, pelatihan, dan evaluasi | System | Tinggi | Akses endpoint admin dengan akun Pengurus harus 403; tanpa token 401 | `test_pengurus_ditolak_impor`, `test_login_dan_peran` |
| F2 | Sistem mengimpor CSV/Excel, memvalidasi kolom, tanggal ganda, harga negatif, kelembapan 0-100; "-" menjadi kosong; satuan ribuan dikali 1.000; impor ulang tidak menggandakan | System | Tinggi | Berkas tanggal ganda ditolak | `test_tanggal_ganda_ditolak`, `test_kolom_wajib`, `test_harga_negatif_ditolak`, `test_strip_menjadi_kosong_dan_dikali_1000`, `test_kelembapan_di_luar_rentang_ditolak`, `test_impor_berkas_ganda_ditolak_api`, `test_impor_ulang_tidak_menggandakan` |
| F3 | Dashboard menampilkan harga terakhir, rata-rata, perubahan 4 minggu, tren; filter komoditas, tahun, musim; eksplorasi, cuaca, profil wilayah | User | Tinggi | Angka sama dengan hitungan manual/notebook | `test_data_awal_termuat`, `test_ringkasan_dan_filter`, `test_wilayah` |
| F4 | Prakiraan 4 dan 12 minggu per komoditas dengan rentang 80% dan galat uji; pilihan model; peringatan data usang | User | Tinggi | `low <= yhat <= high`; evaluasi memuat pembanding Naive | `test_prakiraan_pdf`, `test_horizon_tidak_sah` |
| F5 | Kalender promosi POC: skor komposit per bulan dengan alasan | User | Sedang | Skor Desember = 0,859 dan bulan tertinggi = Desember (nilai terukur kode; blueprint menulis 0,799, lihat CATATAN_AUDIT) | `test_skor_poc_desember` |
| F6 | Laporan PDF prakiraan | User | Sedang | PDF terbuka dan lengkap | `test_prakiraan_pdf` |

### 3.2 Non-fungsional

| ID | Kebutuhan | Level | Cara uji | Hasil terukur |
|---|---|---|---|---|
| N1 | Halaman memuat data < 3 detik | System | Ukur waktu respons API | Median 2-55 ms untuk endpoint baca (mesin uji, SQLite lokal) |
| N2 | Nyaman di ponsel, berbahasa Indonesia | User | Cek tampilan 390 px; UAT dengan pengurus | Tampilan ponsel diperiksa lewat tangkapan layar; UAT belum dilakukan |
| N3 | Akses per peran dipaksa di API; kata sandi dikelola Supabase Auth (di-hash oleh Supabase) | Software | Akses tanpa token | `test_login_dan_peran` |
| N4 | Prakiraan memakai hanya data sebelum titik ramal | Software | Tinjauan kode `forecast.py` | Fitur dibatasi `y[:akhir]` |
| N5 | Tanggal ganda atau data rusak tidak mengubah basis data | System | Tes impor ditolak | `test_impor_berkas_ganda_ditolak_api` |

## 4. Antarmuka eksternal

Antarmuka pengguna: web responsif (lihat SDD bagian 5). Antarmuka perangkat lunak: Supabase Auth (verifikasi token) dan PostgreSQL. Data masuk: berkas .csv/.xlsx maks. 5 MB.

## 5. Use case

```mermaid
flowchart LR
  A([Admin data]) --- U1(Masuk)
  A --- U2(Impor data)
  A --- U3(Latih model dan buat prakiraan)
  A --- U4(Lihat evaluasi model)
  P([Pengurus]) --- U1
  P --- U5(Lihat dashboard dan eksplorasi)
  P --- U6(Lihat prakiraan harga)
  P --- U7(Lihat kalender POC)
  P --- U8(Lihat profil wilayah)
  P --- U9(Unduh laporan PDF)
  A --- U5
  A --- U6
```

### Skenario: Lihat prakiraan harga (UC-06)

- **Aktor:** Pengurus. **Prasyarat:** sudah login; Admin sudah membuat prakiraan untuk komoditas dan horizon itu.
- **Alur utama:** (1) Pengurus membuka halaman Prakiraan. (2) Memilih komoditas, horizon, dan model. (3) Sistem menampilkan harga historis 52 minggu, garis prakiraan, rentang 80%, tabel, dan galat uji. (4) Pengurus mengunduh PDF bila perlu.
- **Alternatif A1:** prakiraan belum ada, sistem menampilkan "Belum ada prakiraan... Minta Admin data membuatnya".
- **Alternatif A2:** data lebih tua dari 14 hari, sistem menampilkan peringatan kuning di semua halaman.

### Skenario: Impor data (UC-02)

- **Aktor:** Admin data. **Prasyarat:** login sebagai admin; berkas .csv/.xlsx.
- **Alur utama:** (1) Memilih berkas. (2) Klik Unggah. (3) Sistem memvalidasi, menyimpan (upsert), mencatat riwayat, menghitung ulang skor POC. (4) Sistem menampilkan laporan impor.
- **Alternatif A1:** kolom wajib hilang, tanggal ganda, harga negatif, kelembapan di luar 0-100: berkas ditolak, tidak ada data berubah.

### Skenario lain

| UC | Aktor | Prasyarat | Alur utama | Alternatif |
|---|---|---|---|---|
| UC-01 Masuk | Admin, Pengurus | Punya akun | Isi email dan sandi, sistem memeriksa, buka Dashboard | Sandi salah: tampil pesan galat |
| UC-03 Latih model | Admin | Data sudah diimpor | Pilih komoditas dan horizon, mulai, pantau proses, hasil disimpan | Data kurang: proses ditolak dengan pesan |
| UC-04 Lihat evaluasi | Admin | Ada hasil latih | Buka Evaluasi, bandingkan galat tiap model | Belum ada hasil: tampil halaman kosong |
| UC-05 Lihat dashboard | Admin, Pengurus | Sudah masuk | Buka Dashboard, lihat ringkasan harga | Data usang: tampil peringatan |
| UC-07 Kalender POC | Admin, Pengurus | Data tersedia | Buka kalender, lihat bulan promosi dan alasannya | Data kurang: tampil pesan |
| UC-08 Profil wilayah | Admin, Pengurus | Sudah masuk | Buka Wilayah, lihat data resmi | - |
| UC-09 Unduh PDF | Admin, Pengurus | Ada prakiraan | Pilih prakiraan, unduh, berkas tersimpan | Gagal: tampil pesan galat |
| UC-10 Jalankan Big Data | Admin | Java dan pyspark tersedia | Pilih proses, jalankan, lihat status dan log | Masih ada proses berjalan: ditolak |

### Kebutuhan tambahan: menu Big Data
Sistem menampilkan hasil pemrosesan Big Data kepada semua pengguna, dan hanya Admin yang dapat menjalankan proses (satu per satu, daftar perintah tetap). Keterlacakan: UC-10, `engine/bigdata.py`, `web-source/src/pages/BigData.tsx`.

UC-01 Masuk, UC-03 Latih model, UC-04 Lihat evaluasi, UC-05 Lihat dashboard, UC-07 Lihat kalender POC, UC-08 Lihat profil wilayah, UC-09 Unduh PDF. Gunakan format yang sama (aktor, prasyarat, alur, alternatif).
