# Deploy: Supabase (database, login) + Docker (engine) + Vercel (web)

## 1. Supabase
1. Buat proyek. SQL Editor: tempel dan jalankan `cangkira_web/supabase/00_ALL_IN_ONE.sql`.
2. Catat: Project URL, anon key, dan connection string (pilih Session pooler).
3. Authentication > Users > Add user. Untuk admin, ubah `role` di tabel `profiles` menjadi `admin`.

## 2. Engine (server Docker, RAM minimal 2 GB)
1. Unggah isi folder ini ke GitHub (Private).
2. Buat layanan Docker dari repositori. Root directory: kosong (pakai `Dockerfile` paling luar). Port 7860.
3. Variabel: `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `ALLOWED_ORIGINS` (alamat Vercel, tanpa garis miring akhir).
4. Cek `https://ALAMAT-ENGINE/api/health` menampilkan `"mode":"supabase"`.

## 3. Web (Vercel)
1. Import repositori yang sama. Root Directory: `cangkira_web/web-source`.
2. Variabel: `VITE_ENGINE_URL` (alamat engine), `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`.
3. Deploy. Setelah dapat alamat web, isi `ALLOWED_ORIGINS` di engine lalu restart.

## 4. Isi data
Masuk sebagai admin > Impor Data > unggah `cangkira_web/engine/seed/harga.xlsx`. Lalu Prakiraan > Terapkan, dan Big Data > Siapkan data.

Tidak ikut online: HDFS/YARN, Kafka, dan server MongoDB.
