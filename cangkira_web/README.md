<div align="center">

# CANGKIRA

### Sistem web prakiraan harga cabai dan bawang serta kalender promosi POC · Desa Cangkringan

*Cangkringan + kira (perkiraan).*

</div>

CANGKIRA membantu pengurus BUMDes dan kelompok tani memperkirakan harga 6 subkomoditas (cabai merah besar, cabai merah keriting, cabai rawit hijau, cabai rawit merah, bawang merah, bawang putih) selama 4 atau 12 minggu ke depan, serta memilih bulan promosi pupuk organik cair (POC).

Pola aplikasi mengikuti [FINECAST](https://github.com/JHONWAKUI/FINECAST) (React + FastAPI + Supabase), tetapi seluruh kode ditulis ulang dan isinya diganti: yang diramal adalah **harga komoditas**, bukan penjualan toko. FINECAST dipakai sebagai rujukan pola arsitektur saja. Repositori itu tidak memuat berkas lisensi, jadi cantumkan sebagai rujukan dan minta izin tim pembuatnya bila CANGKIRA dipublikasikan.

## Fitur

| Halaman | Isi | Peran |
|---|---|---|
| Masuk | Login Supabase Auth, pendaftaran publik dimatikan | Semua (mode Supabase) |
| Dashboard | Harga terakhir, rata-rata, perubahan 4 minggu, tren; filter komoditas, tahun, musim, agregasi | Semua |
| Impor Data | Seret-lepas file CSV/Excel, dialog konfirmasi sebelum unggah, validasi, notifikasi; riwayat impor dengan tombol Lihat | Admin |
| Master Data | Daftar komoditas, cari, tombol Ubah (nama dan kelompok) | Admin |
| Eksplorasi | Pola bulanan, kalender lonjakan, hujan vs kemarau, volatilitas | Semua |
| Cuaca | Hujan dan suhu bulanan, korelasi lag 0-8 minggu (dengan catatan bukan prediktor) | Semua |
| Prakiraan | Pilih komoditas, horizon 4/12 minggu, model; garis, rentang 80%, tabel, unduh PDF | Semua (membuat: Admin) |
| Kalender POC | Skor komposit per bulan beserta alasan | Semua |
| Evaluasi | MAPE/MAE/RMSE lima model, prakiraan vs aktual, riwayat prakiraan dengan tombol Lihat, Hapus (konfirmasi) dan Bandingkan semua model | Admin |
| Profil Wilayah | Luas wilayah, desa, penggunaan lahan, luas panen dan produksi, hujan resmi | Semua |

Tampilan: sidebar, mode terang/gelap (tombol di kanan atas, tersimpan di peramban), font Plus Jakarta Sans, grafik gradien, dan tata letak responsif dengan menu geser di ponsel.

Dua mode dari satu kode: **lokal** (SQLite, tanpa login) dan **Supabase** (PostgreSQL + login + peran).

## Perbandingan dengan FINECAST

| Aspek | FINECAST | CANGKIRA |
|---|---|---|
| Objek ramalan | Penjualan 4 toko | Harga 6 subkomoditas |
| Data masuk | PDF, Excel, CSV penjualan | CSV/Excel harga + cuaca |
| Model | LightGBM, Prophet, Holt-Winters | Naive, Ridge, GBT, Gabungan (+ pembanding musiman) |
| Faktor kalender | Libur, Ramadan, gajian | Musim hujan/kemarau, posisi minggu dalam tahun |
| Keluaran khas | Proyeksi penjualan | Prakiraan harga + bulan promosi POC |
| Peran pengguna | Satu level | Admin data dan Pengurus (dipaksa di API) |
| Basis data | SQLite / Supabase | SQLite / Supabase |
| Pengujian | 10 tes pytest | 16 tes pytest (unit + blackbox API) |

## Teknologi

React 18 + Vite + TypeScript + Recharts · FastAPI + SQLAlchemy + pandas + scikit-learn · SQLite (lokal) / Supabase PostgreSQL · ReportLab + Matplotlib (PDF) · pytest · GitHub Actions.

## Struktur

```text
cangkira_web/
├── engine/              # Backend FastAPI
│   ├── main.py          # API (lapisan presentasi)
│   ├── ingest.py        # Validasi berkas (fungsi murni)
│   ├── forecast.py      # Model (pola Strategy)
│   ├── poc.py           # Skor kalender POC
│   ├── laporan.py       # PDF
│   ├── auth.py          # Login Supabase + peran
│   ├── db.py            # Repository (SQLite/PostgreSQL)
│   ├── schema_sqlite.sql
│   ├── seed/            # harga.xlsx, wilayah.xlsx (data awal)
│   ├── tests/           # pytest
│   └── web/             # hasil build frontend (dibuat otomatis)
├── web-source/          # Frontend React + TypeScript
├── supabase/00_ALL_IN_ONE.sql
├── scripts/pindah_ke_supabase.py
├── docs/                # Panduan, SRS, SDD, pengujian, pemetaan RPS, catatan audit
└── jalankan.sh / JALANKAN_WINDOWS.bat
```

## Jalankan (mode lokal)

Prasyarat: Python 3.11+, Node 18+ (hanya untuk membangun web).

```bash
./jalankan.sh            # Windows: JALANKAN_WINDOWS.bat
```

Buka http://localhost:8000. Data awal dimuat otomatis dari `engine/seed/`. Buka halaman **Prakiraan** lalu klik **Semua komoditas** untuk melatih model (sekitar 15 detik per komoditas).

Langkah lengkap termasuk Supabase dan deploy ada di [docs/PANDUAN_LANGKAH.md](docs/PANDUAN_LANGKAH.md).

## Format data impor

Kolom wajib: `Tanggal`, dan satu atau lebih `Harga_<komoditas>` (kolom bertanda `(Kelompok)` diabaikan). Opsional: `Musim` (Hujan/Kemarau), `Suhu_Udara_C`, `Kelembapan_Relatif_Persen`, `Curah_Hujan_Mm`. Harga di berkas mentah dalam ribuan rupiah (31,25 = Rp31.250) sehingga otomatis dikali 1.000. Tanda "-" menjadi kosong tanpa interpolasi. Tanggal ganda menolak seluruh berkas. Impor ulang memperbarui baris yang sama, bukan menggandakan.

Data awal: 1.400 hari (1 Jan 2023 - 31 Okt 2026), 997 hari berharga. **Tambahkan data November-Desember 2026 sebelum prakiraan dipakai** (aplikasi menampilkan peringatan bila data lebih tua dari 14 hari).

## Model dan hasil uji

Fitur: lag 1, 2, 3, 4, 8, 12 minggu, rata-rata bergerak, rasio tahun sebelumnya, dan posisi minggu dalam tahun (sin/cos). Tiap horizon dilatih terpisah, hanya dengan data sebelum titik ramal. Model Gabungan = rata-rata (Naive + Ridge + GBT). Rentang 80% dari persentil 10-90 galat uji mundur.

MAPE (%), rata-rata 6 komoditas, uji mundur 52 minggu (titik uji digeser 4 minggu), diukur oleh kode ini:

| Model | 4 minggu | 12 minggu |
|---|---|---|
| **Gabungan** | **11,2** | **14,4** |
| Ridge | 11,3 | 18,3 |
| Naive (harga terakhir) | 11,5 | 17,0 |
| GBT | 12,6 | 18,8 |
| Musiman naive (tahun lalu) | 23,6 | 22,8 |

Batasan yang jujur: pada 4 minggu Gabungan hampir sama dengan Naive; nilai tambahnya terlihat di 12 minggu. Cabai rawit merah paling sulit (MAPE 12 minggu 23,0%). Gabungan dipilih setelah melihat hasil uji dan belum di-tuning, jadi angkanya bisa terlalu optimis. Prophet, SARIMA, dan LSTM tidak diuji.

## Endpoint API

Dokumentasi interaktif: `http://localhost:8000/docs`. Semua di bawah `/api`.

| Endpoint | Fungsi | Peran |
|---|---|---|
| `GET /health` | Cek layanan dan mode | Publik |
| `GET /me`, `/status`, `/commodities` | Pengguna, rentang data, daftar komoditas | Login |
| `POST /import` | Unggah dan validasi berkas | Admin |
| `GET /imports` | Riwayat impor | Login |
| `GET /series`, `/summary`, `/explore`, `/weather` | Data dashboard dan analisis | Login |
| `POST /forecast/start`, `GET /forecast/job/{id}` | Latih dan ramal di latar belakang | Admin / Login |
| `GET /runs`, `/runs/{id}`, `DELETE /runs/{id}` | Riwayat prakiraan | Login / Admin |
| `GET /evaluation`, `/accuracy` | Evaluasi model dan realisasi | Admin |
| `GET /poc`, `/region` | Kalender POC, profil wilayah | Login |
| `GET /report/{id}` | Laporan PDF | Login |

## Pengujian

```bash
cd engine && pip install -r requirements.txt -r requirements-dev.txt && pytest -v
```

16 tes lulus pada 22 Desember 2026 (mode lokal). Rincian di [docs/PENGUJIAN.md](docs/PENGUJIAN.md).

## Keamanan

Token Supabase diverifikasi ke Supabase Auth pada setiap permintaan; peran dibaca dari tabel `profiles` dan dipaksa di API (Pengurus ditolak di impor, pelatihan, dan evaluasi). Row Level Security aktif pada semua tabel. Kunci rahasia basis data hanya ada di engine, tidak di frontend. Header keamanan dipasang. Atur `ALLOWED_ORIGINS` saat deploy (bawaan `*`). Jangan mengunggah `.env`.

## Keterbatasan yang diketahui

- **Mode Supabase belum diuji terhadap PostgreSQL sungguhan.** Skema SQL, migrasi, dan login hanya diuji lewat SQLite dan Supabase Auth tiruan. Jalankan langkah verifikasi di PANDUAN_LANGKAH.md bagian 4.
- Harga adalah harga pasar tingkat pedagang eceran, bukan harga petani di Cangkringan.
- Skor POC adalah aturan penilaian, bukan ramalan penjualan.
- Job pelatihan berjalan di thread dalam satu proses engine; untuk banyak pengguna serentak gunakan antrean (di luar lingkup).
- Data 1.400 baris bukan Big Data; komponen Hadoop/Spark/Kafka ada di kit terpisah (`bigdata_kit/`) sebagai simulasi arsitektur yang siap diskalakan.
