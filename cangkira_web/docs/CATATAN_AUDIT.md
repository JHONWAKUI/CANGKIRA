# Catatan Audit: Blueprint, Proyek ZIP, dan Repo FINECAST

Hasil pemeriksaan pada 21 Desember 2026. Setiap butir sudah dibandingkan dengan data atau kode yang benar-benar dijalankan.

## 1. Apa isi ZIP awal (`cangkira_1.zip`)

Prototipe web **CANGKIRA v1** (FastAPI + satu `index.html`, MongoDB Atlas untuk penyimpanan hasil), dengan pipeline scikit-learn (`pipeline.py`) dan data Excel. Berjalan baik: login satu sandi, 6 komoditas, prakiraan 4 dan 12 minggu, kalender POC, evaluasi, unduh data. Versi lengkap bergaya FINECAST yang Anda minta ada di `cangkira_web/`.

## 2. Verifikasi klaim blueprint

| Klaim blueprint | Hasil pemeriksaan |
|---|---|
| Data 1.400 hari, 997 hari berharga, 1 Jan 2023 - 31 Okt 2026 | **Benar** (harga terakhir 30 Okt 2026) |
| MAPE Gabungan 11,1% (4 mg) dan 14,4% (12 mg) | **Hampir benar**: terukur 11,2 dan 14,4; selisih 0,1 poin pada 4 minggu |
| Naive 11,3 / 17,0; Ridge 11,1 / 18,2 | Terukur Naive 11,5 / 17,0; Ridge 11,3 / 18,3. Selisih kecil, kemungkinan versi pustaka |
| Skor POC Desember 0,799 (F5) | **Berbeda**: kode menghasilkan **0,859**. Bulan tertinggi tetap Desember. Tes memakai 0,859 |
| README v1: bulan prioritas "Des, Jan, Feb" vs laporan "Des, Mar, Feb" | **Tidak konsisten**; kalender tampil dari skor kode saat ini. Samakan narasi dengan keluaran |
| "Tidak ada korelasi cuaca-harga yang signifikan" | **Tidak sepenuhnya**: dari 54 uji lag, 8 bernilai p < 0,05 tanpa koreksi uji berganda (kebetulan saja diharapkan ±3). Aplikasi menampilkan angka itu dan menyatakan cuaca bukan prediktor |
| Gabungan lebih baik dari Naive | **Benar pada 12 minggu** (14,4 vs 17,0); pada 4 minggu hampir sama (11,2 vs 11,5) |

Jadi blueprint sebagian besar benar, tetapi **belum "sempurna"**: satu angka (0,799) dan satu narasi (bulan prioritas) tidak cocok dengan kode, dan klaim korelasi cuaca perlu dilunakkan.

## 3. Perbandingan dengan FINECAST (kode dibaca, bukan hanya README)

Kelebihan FINECAST yang diadopsi polanya: React + FastAPI + Supabase, impor dengan validasi, job latar belakang, PDF, evaluasi dengan pembanding, CI, tes. Temuan yang tidak diikuti:

- Repositori **tidak memiliki berkas lisensi**; kode tidak disalin, hanya pola arsitektur yang dirujuk.
- README menyebut folder `docs/` yang tidak ada di repositori.
- Workflow CI menjalankan `cd web`, tetapi folder frontend bernama `web-source`; periksa sebelum mengandalkan CI itu.
- Sistem satu level pengguna; CANGKIRA menambahkan dua peran yang dipaksa di API.

## 4. Kekurangan CANGKIRA v1 yang diperbaiki di v2

| v1 | v2 |
|---|---|
| Satu sandi bersama, tanpa peran | Supabase Auth + peran admin/pengurus, RLS |
| MongoDB Atlas (berbayar di luar paket gratis) | Supabase PostgreSQL; SQLite untuk lokal |
| Satu `index.html` | React + TypeScript + Recharts, responsif |
| Impor dinonaktifkan di Vercel | Impor, riwayat, validasi lengkap |
| Tanpa tes | 15 tes pytest, CI |
| Tanpa profil wilayah, cuaca, laporan PDF | Ada |
| Prakiraan dihitung ulang manual | Job latar belakang, riwayat, realisasi vs prakiraan |

## 5. Pertanyaan terbuka untuk mitra dan dosen

1. Apakah mitra setuju menjadikan harga PIHPS (eceran) sebagai proksi harga petani?
2. Siapa Admin data dan siapa Pengurus; berapa akun?
3. Dosen Big Data: apakah PostgreSQL/Supabase boleh menggantikan MongoDB pada proyek akhir? Materi UTS minggu 8 di RPS tampaknya salah salin.
4. Dosen ADPL: minggu 14-15 menilai pengujian atau presentasi?
5. Izin penggunaan pola FINECAST bila dipublikasikan.
