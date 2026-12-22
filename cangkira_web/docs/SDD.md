# Software Design Description (SDD) · CANGKIRA

Versi 1.0 · 21 Desember 2026. Diagram memakai Mermaid (tampil otomatis di GitHub). Untuk tugas RPS minggu 4-6, gambar ulang dengan draw.io/StarUML agar notasi UML/Gane-Sarson/Crow's Foot sesuai dan sertakan sebagai gambar.

## 1. Arsitektur

Gaya **berlapis (layered) klien-server**:

```mermaid
flowchart TB
  subgraph Klien
    W[React + TypeScript + Recharts]
  end
  subgraph Engine["Engine FastAPI"]
    API[main.py: API dan otorisasi]
    SV[ingest.py · forecast.py · poc.py · laporan.py]
    RP[db.py: Repository]
    AU[auth.py]
  end
  subgraph Supabase
    SA[Supabase Auth]
    PG[(PostgreSQL)]
  end
  W -- "HTTPS + token JWT" --> API
  W -- login --> SA
  API --> AU --> SA
  API --> SV --> RP --> PG
```

Mode lokal: tanpa Supabase; `db.py` memakai SQLite dan `auth.py` memberi peran admin.

**Pola desain.**
- *Repository* (`db.py`): seluruh akses basis data lewat `q()` dan `run()`; SQL yang sama berjalan di SQLite dan PostgreSQL.
- *Strategy* (`forecast.py`): setiap model (naive, ridge, gbt, gabungan) adalah satu kunci pada hasil `ramal_semua`, dipilih lewat parameter `model`; model baru cukup menambah satu entri.

## 2. Alur proses (Activity Diagram: Buat prakiraan)

```mermaid
flowchart TD
  S([Mulai]) --> A[Admin memilih komoditas, horizon, model]
  A --> B[Klik Buat prakiraan baru]
  B --> C{Peran admin?}
  C -- tidak --> X[Tolak 403] --> E([Selesai])
  C -- ya --> D[Buat job latar belakang]
  D --> F[Ambil harga dari basis data]
  F --> G[Rata-ratakan per minggu]
  G --> H{Minimal 110 minggu?}
  H -- tidak --> Y[Job gagal dengan pesan] --> E
  H -- ya --> I[Uji mundur 52 minggu semua model]
  I --> J[Ramal dengan model terpilih]
  J --> K[Hitung rentang 80 persen]
  K --> L[Simpan run dan hasil]
  L --> M[UI menampilkan grafik dan tabel]
  M --> E
```

## 3. Data Flow Diagram

**Level 0 (diagram konteks)**

```mermaid
flowchart LR
  AD[Admin data] -- berkas harga dan cuaca --> SYS((CANGKIRA))
  SYS -- laporan impor --> AD
  PG[Pengurus] -- permintaan lihat --> SYS
  SYS -- dashboard, prakiraan, PDF --> PG
  PIHPS[Sumber data PIHPS dan NASA POWER] -. diunduh manual .-> AD
```

**Level 1**

```mermaid
flowchart LR
  AD[Admin data] -- berkas --> P1((1.0 Impor))
  P1 -- harga tervalidasi --> D1[(D1 Harga)]
  P1 -- cuaca --> D2[(D2 Cuaca)]
  D1 --> P2((2.0 Analisis))
  D2 --> P2
  P2 -- skor POC --> D3[(D3 Skor POC)]
  D1 --> P3((3.0 Peramalan))
  P3 -- prakiraan dan galat --> D4[(D4 Prakiraan)]
  D1 --> P4((4.0 Penyajian))
  D3 --> P4
  D4 --> P4
  P4 -- dashboard dan PDF --> PE[Pengurus]
```

| Proses | Masukan | Keluaran | Data store | Kode |
|---|---|---|---|---|
| 1.0 Impor | Berkas Admin | Data tervalidasi, riwayat | D1 Harga (`prices`), D2 Cuaca (`weather_daily`) | `ingest.py`, `POST /api/import` |
| 2.0 Analisis | D1, D2 | Statistik, skor POC | D3 (`poc_scores`) | `poc.py`, `/api/explore`, `/api/weather` |
| 3.0 Peramalan | D1 | Prakiraan dan galat | D4 (`forecast_runs`, `forecast_results`) | `forecast.py`, `/api/forecast/start` |
| 4.0 Penyajian | D1-D4 | Dashboard, PDF | - | React, `laporan.py` |

## 4. Model data

**Conceptual:** satu Komoditas punya banyak Harga dan banyak Prakiraan (Run); satu Run punya banyak Hasil per minggu; Cuaca per hari; Skor POC per bulan; Profil per pengguna.

**Logical dan physical (Crow's Foot):**

```mermaid
erDiagram
  COMMODITIES ||--o{ PRICES : "memiliki"
  COMMODITIES ||--o{ FORECAST_RUNS : "diramal"
  FORECAST_RUNS ||--|{ FORECAST_RESULTS : "menghasilkan"
  COMMODITIES { text id PK "mis. cabai_rawit_merah" text name text group_name }
  PRICES { text commodity_id PK,FK date date PK int price_rp "Rp per kg, boleh null" }
  WEATHER_DAILY { date date PK text season float temp_c float humidity_pct float soil_moisture float rain_mm }
  FORECAST_RUNS { bigint id PK text commodity_id FK text model int horizon date data_until float mape float mae float rmse float naive_mape text evaluation text created_by timestamptz created_at }
  FORECAST_RESULTS { bigint run_id PK,FK int step PK date date int yhat int low int high }
  POC_SCORES { int month PK float score float price_rank float spike_rank float rain_rank text reason }
  IMPORT_HISTORY { bigint id PK text filename int total_rows int price_rows int missing_price date date_from date date_to text imported_by timestamptz imported_at }
  PROFILES { uuid user_id PK text email text role "admin atau pengurus" }
  REGION_DATA { text data_type text region float value text unit }
  HARVEST_DATA { text commodity text metric int year float value }
  WEATHER_MONTHLY { date date PK int rainy_days float rainfall_mm }
```

**Kamus data (field utama).**

| Tabel.Field | Tipe | Satuan | Aturan |
|---|---|---|---|
| prices.date | date | YYYY-MM-DD | Wajib; unik bersama commodity_id |
| prices.price_rp | integer | Rp/kg | > 0; "-" disimpan sebagai tidak ada baris; tanpa interpolasi |
| weather_daily.rain_mm | numeric | mm | >= 0 |
| weather_daily.humidity_pct | numeric | % | 0 sampai 100 |
| weather_daily.season | text | - | Hujan atau Kemarau |
| forecast_runs.horizon | integer | minggu | 4 atau 12 |
| forecast_results.yhat, low, high | integer | Rp/kg | low <= yhat <= high |
| forecast_runs.mape | numeric | % | Rata-rata galat absolut relatif uji mundur |
| poc_scores.score | numeric | 0-1 | Rata-rata peringkat persentil tiga faktor |
| profiles.role | text | - | admin atau pengurus |

### ERD konseptual
```mermaid
erDiagram
    KOMODITAS ||--o{ HARGA : memiliki
    KOMODITAS ||--o{ PRAKIRAAN : diramal
    PENGGUNA ||--o{ RIWAYAT_IMPOR : melakukan
    TANGGAL ||--o{ HARGA : dicatat
    TANGGAL ||--o| CUACA : memiliki
```

## 5. Rancangan antarmuka

Menu: Dashboard · Impor Data (admin) · Eksplorasi · Cuaca · Prakiraan · Kalender POC · Evaluasi (admin) · Profil Wilayah. Di ponsel menu pindah ke bar bawah. Prinsip usability yang diterapkan: bahasa Indonesia sederhana, peringatan data usang di semua halaman, rentang ketidakpastian selalu tampil, mode terang/gelap otomatis, kontrol berlabel (`aria-label`). Tangkapan layar tiap halaman dapat dihasilkan dari aplikasi yang berjalan dan dipakai sebagai mockup/bukti.

## 6. Rancangan komponen kode

| Modul | Tanggung jawab | Ketergantungan |
|---|---|---|
| `main.py` | Rute, otorisasi, orkestrasi, job latar belakang | semua modul |
| `ingest.py` | Baca dan validasi berkas | pandas |
| `forecast.py` | Fitur, model, uji mundur, rentang | scikit-learn |
| `poc.py` | Skor komposit | pandas |
| `laporan.py` | PDF | reportlab, matplotlib |
| `auth.py` | Verifikasi token, peran | Supabase Auth, `db.py` |
| `db.py` | Repository | SQLAlchemy |

## 7. Matriks keterlacakan (SRS ke SDD, kode, dan tes)

| Kebutuhan | Bagian SDD | Kode | Tes |
|---|---|---|---|
| F1 | 1, 6 | `auth.py`, dependensi `admin` pada `main.py` | `test_pengurus_ditolak_impor`, `test_login_dan_peran` |
| F2 | 3 (1.0), 4 | `ingest.py`, `simpan_impor` | 7 tes impor |
| F3 | 3 (4.0), 5 | `/api/summary`, `/api/series`, `Dashboard.tsx`, `Eksplorasi.tsx`, `Cuaca.tsx`, `Wilayah.tsx` | `test_ringkasan_dan_filter`, `test_wilayah` |
| F4 | 2, 3 (3.0) | `forecast.py`, `Prakiraan.tsx` | `test_prakiraan_pdf`, `test_horizon_tidak_sah` |
| F5 | 3 (2.0) | `poc.py`, `Poc.tsx` | `test_skor_poc_desember` |
| F6 | 3 (4.0) | `laporan.py` | `test_prakiraan_pdf` |
| N3 | 1 | `auth.py`, RLS di `00_ALL_IN_ONE.sql` | `test_login_dan_peran` |
