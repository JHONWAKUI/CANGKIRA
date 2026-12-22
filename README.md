<div align="center">

<img src="cangkira_web/web-source/public/ikon.svg" alt="Logo CANGKIRA" width="96">

# CANGKIRA

### Pemantauan dan Prakiraan Harga Cabai dan Bawang

*Membaca arah harga, memilih waktu promosi yang tepat.*

Sistem web untuk memperkirakan harga cabai dan bawang serta menentukan bulan promosi **pupuk organik cair (POC)**, dengan konteks **Kapanewon Cangkringan**.

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-engine-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Vite-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E?logo=supabase&logoColor=white)](https://supabase.com/)
[![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel&logoColor=white)](https://vercel.com/)
[![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)

</div>

---

## Daftar Isi

1. [Tentang Proyek](#tentang-proyek)
2. [Fitur Utama](#fitur-utama)
3. [Teknologi](#teknologi)
4. [Arsitektur dan Mode Operasi](#arsitektur-dan-mode-operasi)
5. [Struktur Repositori](#struktur-repositori)
6. [Memulai (Mode Lokal)](#memulai-mode-lokal)
7. [Mode Daring](#mode-daring)
8. [Format Data dan Impor](#format-data-dan-impor)
9. [Model Prakiraan](#model-prakiraan)
10. [Hasil Evaluasi](#hasil-evaluasi)
11. [Endpoint API](#endpoint-api)
12. [Big Data](#big-data)
13. [Power BI](#power-bi)
14. [Pengujian](#pengujian)
15. [Keamanan](#keamanan)
16. [Keterbatasan yang Diketahui](#keterbatasan-yang-diketahui)
17. [Pengembang](#pengembang)

---

## Tentang Proyek

Harga cabai dan bawang berubah cepat, sehingga sulit menentukan kapan promosi POC paling relevan. **CANGKIRA** memusatkan data harga dan cuaca, menampilkan trennya, memperkirakan harga 4 dan 12 minggu ke depan, lalu menyusun kalender promosi per bulan.

**Komoditas:** Bawang Merah, Bawang Putih, Cabai Merah Besar, Cabai Merah Keriting, Cabai Rawit Hijau, dan Cabai Rawit Merah.

Proyek ini menjadi studi kasus mata kuliah **Analisis dan Desain Perangkat Lunak** dan **Big Data**, S1 Teknik Informatika, Universitas Negeri Surabaya.

---

## Fitur Utama

- **Dashboard**: harga terakhir, rata-rata, perubahan 4 minggu, tren, dan ringkasan semua komoditas.
- **Impor data**: CSV/Excel dengan validasi; impor ulang tidak menggandakan data.
- **Master data**: mengubah nama tampilan komoditas.
- **Analisis**: temuan Q1–Q4, statistik dan EDA, eksplorasi, serta cuaca.
- **Kalender POC**: skor promosi 12 bulan beserta alasannya.
- **Prakiraan**: horizon 4 dan 12 minggu dengan rentang 80% dan laporan PDF.
- **Evaluasi**: MAPE, MAE, RMSE, pembanding Naive, dan realisasi prakiraan tersimpan.
- **Profil wilayah**: profil, panen, dan hujan bulanan.
- **Big Data**: MapReduce, Spark, MongoDB, dan streaming.
- **Dua peran**: **Admin data** (semua menu) dan **Pengurus** (tanpa Impor Data, Master Data, dan Evaluasi).
- **Antarmuka**: bahasa Indonesia, mode terang/gelap, dan responsif.

---

## Teknologi

| Komponen | Teknologi |
|---|---|
| Frontend | React 18, Vite, TypeScript, Recharts |
| Backend / API | Python 3.11, FastAPI, SQLAlchemy, pandas, Uvicorn |
| Machine learning | scikit-learn (Ridge, Gradient-Boosted Trees) |
| Basis data | SQLite (lokal), PostgreSQL Supabase (daring) |
| Autentikasi | Supabase Auth (mode daring) |
| Laporan PDF | ReportLab, Matplotlib |
| Big Data | Hadoop MapReduce, PySpark 3.5, MongoDB, Kafka |
| Visualisasi BI | Power BI (format PBIP) |
| Deployment | Vercel (web dan engine berbasis Docker) |

---

## Arsitektur dan Mode Operasi

```mermaid
flowchart LR
  U[Pengguna] --> W[Web React · Vercel]
  W -- login --> A[Supabase Auth]
  W -- HTTPS + token --> E[Engine FastAPI · Vercel]
  E --> DB[(Supabase PostgreSQL)]
  PBI[Power BI] -- akun baca saja --> DB
```

| Aspek | Mode lokal | Mode daring |
|---|---|---|
| Basis data | SQLite | Supabase PostgreSQL |
| Login | Akun lokal bawaan | Supabase Auth |
| Antarmuka | Disajikan engine di `localhost:8000` | Dihosting di Vercel |
| Menjalankan | `JALANKAN_WINDOWS.bat` / `jalankan.sh` | Dua proyek Vercel dari satu repositori |

---

## Struktur Repositori

```text
CANGKIRA/
├── Dockerfile              # Image engine
├── Dockerfile.vercel       # Image engine untuk Vercel
├── bigdata_kit/            # MapReduce, Spark, MongoDB, streaming, pipeline
└── cangkira_web/
    ├── engine/             # Backend FastAPI, data awal, tes
    ├── powerbi/            # Proyek Power BI (CANGKIRA.pbip)
    ├── scripts/            # Pembuat PBIP, pindah data, ringkasan Big Data
    ├── supabase/           # Skrip SQL mode daring
    ├── web-source/         # Frontend React + TypeScript
    ├── JALANKAN_WINDOWS.bat
    └── jalankan.sh
```

---

## Memulai (Mode Lokal)

**Prasyarat:** Python 3.11, Node.js 20, dan Git.

**Windows**

```powershell
git clone https://github.com/JHONWAKUI/CANGKIRA.git
cd CANGKIRA\cangkira_web
.\JALANKAN_WINDOWS.bat
```

**macOS / Linux**

```bash
git clone https://github.com/JHONWAKUI/CANGKIRA.git
cd CANGKIRA/cangkira_web
chmod +x jalankan.sh
./jalankan.sh
```

Buka **http://localhost:8000**. Data awal dimuat otomatis.

| Peran | Email | Kata sandi |
|---|---|---|
| Admin data | `admin@cangkira.local` | `admin123` |
| Pengurus | `pengurus@cangkira.local` | `pengurus123` |

> Akun ini hanya untuk mode lokal. Jangan dipakai di server publik.

---

## Mode Daring

1. **Supabase**: jalankan `cangkira_web/supabase/00_ALL_IN_ONE.sql`, matikan pendaftaran publik, lalu buat akun pengguna.
2. **Engine**: impor repositori ke Vercel dengan Root Directory folder utama (`Dockerfile.vercel`).
3. **Web**: buat proyek Vercel kedua dengan Root Directory `cangkira_web/web-source`.

| Komponen | Variabel lingkungan |
|---|---|
| Engine | `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `ALLOWED_ORIGINS`, `BIGDATA_ONLINE`, `PORT` |
| Web | `VITE_ENGINE_URL`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_POWERBI_URL` |

Isi `ALLOWED_ORIGINS` dengan alamat web; nilai bawaannya mengizinkan semua asal. Untuk Vercel paket gratis, disarankan `BIGDATA_ONLINE=0`.

---

## Format Data dan Impor

Berkas `.xlsx` atau `.csv` berisi kolom `Tanggal` dan `Harga_*`, beserta data cuaca. Template tersedia di halaman **Impor Data**. Data harga bersumber dari PIHPS (eceran) dan cuaca dari NASA POWER, diunduh manual.

| Data awal | Nilai |
|---|---|
| Rentang berkas | 1 Januari 2023 – 31 Oktober 2026 (1.400 hari) |
| Hari berharga | 997 |
| Komoditas | 6 |

**Validasi:** tanggal ganda, harga negatif, dan kelembapan di luar 0–100 ditolak; tanda `-` dianggap kosong; harga dalam ribuan dikali 1.000.

---

## Model Prakiraan

| Model | Keterangan |
|---|---|
| **Gabungan** (disarankan) | Rata-rata Naive, Ridge, dan GBT |
| **Naive** | Harga terakhir |
| **Ridge Regression** | Regresi linear teregularisasi |
| **Gradient-Boosted Trees** | Model pohon bertahap |

- Harga harian dirata-ratakan menjadi mingguan; minimal 110 minggu data.
- Fitur hanya memakai data sebelum titik ramal.
- Rentang 80% diambil dari galat uji mundur model Gabungan (perkiraan kasar).

---

## Hasil Evaluasi

Uji mundur 52 minggu, 11 titik uji per komoditas, rata-rata 6 komoditas (MAPE, %):

| Model | 4 minggu | 12 minggu |
|---|---|---|
| **Gabungan** | **11,2** | **14,4** |
| Ridge | 11,3 | 18,3 |
| Naive | 11,5 | 17,0 |
| GBT | 12,6 | 18,8 |
| Musiman naive | 23,6 | 22,8 |

Gabungan unggul jelas pada 12 minggu; pada 4 minggu hampir setara dengan Naive.

---

## Endpoint API

Dokumentasi interaktif tersedia di `http://localhost:8000/docs`.

| Metode dan path | Fungsi |
|---|---|
| `GET /api/health` | Pemeriksaan layanan |
| `GET /api/me`, `GET /api/status` | Pengguna dan status data |
| `GET /api/commodities`, `PUT /api/commodities/{cid}` | Master komoditas |
| `POST /api/import`, `GET /api/imports` | Impor dan riwayat |
| `GET /api/series`, `/api/summary`, `/api/explore`, `/api/weather`, `/api/analisis` | Data dan analisis |
| `GET /api/poc`, `GET /api/region` | Kalender POC dan profil wilayah |
| `POST /api/forecast/start`, `GET /api/forecast/job/{jid}` | Job prakiraan |
| `GET /api/runs`, `GET` / `DELETE /api/runs/{rid}` | Prakiraan tersimpan |
| `GET /api/evaluation`, `GET /api/accuracy` | Evaluasi dan realisasi |
| `GET /api/report/{rid}` | Laporan PDF |
| `GET /api/bigdata`, `POST /api/bigdata/{tid}`, `GET /api/bigdata/{tid}/log` | Proses Big Data |

Pada mode daring, endpoint data memerlukan token login. Impor, ubah komoditas, latih, hapus, evaluasi, dan menjalankan Big Data khusus admin.

---

## Big Data

Folder [`bigdata_kit/`](bigdata_kit) berisi MapReduce (Java), Spark (RDD, SQL, MLlib), MongoDB, streaming, dan `pipeline_end_to_end.py`. Data 1.400 hari **bukan** skala Big Data; bagian ini adalah simulasi arsitektur. HDFS, Kafka, dan server MongoDB tidak ikut dihosting.

---

## Power BI

Buka `cangkira_web/powerbi/CANGKIRA.pbip` di Power BI Desktop. Laporan memuat filter tanggal, komoditas, dan musim, KPI, grafik tren dan batang, serta tabel ringkasan.

- Koneksi ke Supabase memakai akun baca saja (`supabase/02_power_bi.sql`).
- Penyematan di web memakai `VITE_POWERBI_URL` (*Publish to web* atau `reportEmbed`) dan bergantung pada izin akun Power BI.

---

## Pengujian

```bash
cd cangkira_web/engine
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

```bash
cd bigdata_kit
pip install -r ../cangkira_web/engine/requirements-bigdata.txt
pytest tests
```

| Jenis | Hasil tercatat |
|---|---|
| Tes engine | 16 lulus (23 Desember 2026) |
| Tes Big Data | 13 lulus (21 Desember 2026) |
| Build web | Berhasil |
| Waktu respons baca (lokal, SQLite) | Median 2–55 ms |
| UAT dengan pengguna | Belum dilakukan |

---

## Keamanan

- Autentikasi Supabase Auth; pendaftaran publik dimatikan.
- Peran diperiksa di API, bukan hanya di tampilan.
- Frontend hanya memakai *anon/publishable key*.
- **Jangan** mengunggah `.env`, kata sandi database, atau *service_role key*.

---

## Keterbatasan yang Diketahui

- Prakiraan adalah perkiraan, bukan jaminan harga.
- Harga eceran dipakai sebagai proksi; bukan harga tingkat petani.
- Cuaca ditampilkan sebagai informasi, bukan prediktor model.
- Pelatihan banyak komoditas dapat melewati batas waktu Vercel; latih dari komputer lokal.
- Berkas CI berada di `cangkira_web/.github/`, sehingga belum dijalankan GitHub Actions.
- Di luar lingkup: transaksi jual beli, aplikasi mobile native, dan prakiraan penjualan POC.

---

## Pengembang

| Nama | NIM | Peran |
|---|---|---|
| _(isi nama)_ | _(isi NIM)_ | _(isi peran)_ |

**Dosen pengampu:** _(isi nama dosen)_

---

<div align="center">

CANGKIRA · Pemantauan dan Prakiraan Harga Cabai dan Bawang · Surabaya, 2026

</div>
