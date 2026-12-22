# Panduan Langkah demi Langkah CANGKIRA

Urutan ini membawa Anda dari nol sampai aplikasi berjalan, berbasis Supabase, lalu terpasang online, dan terpetakan ke RPS. Kerjakan berurutan. Tiap langkah punya **hasil yang harus terlihat**; jika tidak sama, berhenti dan perbaiki dulu.

Perintah di bawah memakai Mac/Linux. Untuk Windows PowerShell, ganti `source .venv/bin/activate` dengan `.venv\Scripts\activate`, dan `export X=y` dengan `$env:X="y"`.

---

## Bagian 1. Siapkan perangkat

1. Pasang **Python 3.11+** (centang "Add to PATH" di Windows), **Node.js 18+**, dan **Git**.
2. Ekstrak `CANGKIRA_revisi.zip`, buka folder `cangkira_web` di VS Code, lalu buka Terminal.
3. Cek versi: `python --version`, `node --version`, `git --version`.
   **Hasil:** ketiganya menampilkan nomor versi.

## Bagian 2. Jalankan mode lokal (SQLite, tanpa login)

1. Jalankan `./jalankan.sh` (Windows: klik dua kali `JALANKAN_WINDOWS.bat`).
   Skrip membuat lingkungan Python, memasang dependensi, membangun web, dan menyalakan engine.
2. Buka http://localhost:8000.
   **Hasil:** halaman CANGKIRA terbuka, dan ada peringatan kuning "Data harga terakhir 2026-10-30 ...". Peringatan itu benar, karena data memang berhenti 30 Oktober 2026.
3. Buka menu **Dashboard** di sidebar kiri: ada 4 kartu angka berwarna dan grafik tren. Buka **Profil Wilayah** dan **Kalender POC**: grafik tampil. Klik ikon bulan/matahari di kanan atas untuk mengganti mode gelap dan terang.
4. Buka menu **Prakiraan**, klik **Prakiraan semua komoditas**, lalu **Mulai** pada dialog konfirmasi, dan tunggu sekitar 90 detik.
   **Hasil:** notifikasi selesai, grafik garis hijau + garis oranye putus-putus + area oranye (rentang), dan tabel 12 baris.
5. Klik **Unduh PDF**. **Hasil:** berkas PDF 2 halaman terunduh dan bisa dibuka.
6. Buka menu **Evaluasi**. **Hasil:** grafik batang dan tabel MAPE lima model; daftar prakiraan tersimpan punya tombol **Lihat** (detail dan PDF) dan **Hapus** (dengan konfirmasi); baris rata-rata Gabungan sekitar 11,2 (4 minggu) dan 14,4 (12 minggu).
7. Hentikan dengan `Ctrl+C`.

Jika `jalankan.sh` gagal membangun web, jalankan manual: `cd web-source && npm install && npm run build`.

## Bagian 3. Tambahkan data terbaru (wajib sebelum dipakai nyata)

1. Unduh harga PIHPS untuk November dan Desember 2026 dan cuaca NASA POWER pada periode yang sama.
2. Unduh template di menu **Impor Data > Unduh template Excel** dan isi sheet `Data` (petunjuk di sheet kedua). Formatnya: kolom `Tanggal`, `Musim`, `Suhu_Udara_C`, `Kelembapan_Relatif_Persen`, `Curah_Hujan_Mm`, `Harga_<komoditas>` (satuan ribuan rupiah dibolehkan).
3. Buka **Impor Data**, seret atau pilih berkas, klik **Unggah**, lalu **Ya, unggah** pada dialog konfirmasi.
   **Hasil:** notifikasi hijau berisi jumlah baris dan rentang tanggal; baris baru muncul di Riwayat impor (tombol **Lihat** membuka rinciannya); peringatan "Data usang" hilang bila datanya baru.
4. Uji ketahanan: unggah berkas dengan dua baris bertanggal sama. **Hasil:** ditolak dengan pesan "Tanggal ganda di baris ...".
5. Kembali ke **Prakiraan** dan klik **Terapkan** untuk membuat prakiraan baru. Buka **Evaluasi**: tabel "Prakiraan vs aktual" terisi bila ada data setelah tanggal prakiraan lama.

## Bagian 4. Pindah ke Supabase (pengganti MongoDB Atlas)

Supabase memberi PostgreSQL + login. Paket gratisnya cukup untuk data sekecil ini, tetapi **cek batas paket di situs Supabase saat Anda mendaftar** karena kebijakan bisa berubah.

1. Daftar di supabase.com dan buat **New project** (catat *Database password*; pilih region terdekat).
2. Buka **SQL Editor > New query**, tempel seluruh isi `supabase/00_ALL_IN_ONE.sql`, klik **Run**.
   **Hasil:** "Success. No rows returned". Di **Table Editor** muncul 12 tabel.
3. Buka **Authentication > Providers > Email**: matikan **Allow new users to sign up**.
4. Buka **Authentication > Users > Add user**: buat dua akun (misal `admin@...` dan `pengurus@...`) dengan "Auto Confirm User" dicentang.
5. Di **SQL Editor** jadikan satu akun Admin:
   `update public.profiles set role = 'admin' where email = 'admin@contoh.com';`
   **Hasil:** tabel `profiles` memuat dua baris; satu berperan `admin`.
6. Ambil kredensial:
   - **Project Settings > API**: salin `Project URL` dan `anon public key`.
   - **Project Settings > Database > Connection string > URI**: salin alamat dan ganti `[YOUR-PASSWORD]`. Bila koneksi langsung gagal (IPv6), pakai alamat **Session pooler**.
7. Buat `engine/.env` dari `engine/.env.example`:
   ```
   DATABASE_URL=postgresql://postgres.xxxx:SANDI@aws-0-...pooler.supabase.com:5432/postgres
   SUPABASE_URL=https://xxxx.supabase.co
   SUPABASE_ANON_KEY=eyJ...
   ALLOWED_ORIGINS=http://localhost:5173
   ```
8. Data awal **otomatis** masuk ke Supabase saat engine pertama kali menyala (lokal atau online), asalkan langkah 2 sudah dijalankan dan `DATABASE_URL` terisi. Tunggu sampai terminal menampilkan `Application startup complete`, lalu cek Table Editor: `prices` berisi 5982 baris. Skrip `pindah_ke_supabase.py` hanya perlu bila Anda ingin memindahkan data tambahan dari SQLite lokal.
9. Buat `web-source/.env` dari `.env.example` (isi `VITE_SUPABASE_URL` dan `VITE_SUPABASE_ANON_KEY`; `VITE_ENGINE_URL=http://localhost:8000`).
10. Terminal 1: `cd engine && source .venv/bin/activate && uvicorn main:app --port 8000`.
    Terminal 2: `cd web-source && npm run dev`, buka http://localhost:5173.
    **Hasil:** muncul layar **Masuk**. Masuk sebagai Pengurus: menu Impor Data, Master Data, dan Evaluasi tidak ada, dan tombol Terapkan tidak ada. Masuk sebagai Admin: semua ada.
11. **Verifikasi wajib** (bagian ini belum diuji oleh pembuat kode terhadap PostgreSQL sungguhan): lakukan impor, buat satu prakiraan, unduh PDF. Jika ada galat SQL, salin pesannya dari terminal engine; kemungkinan besar penyesuaian kecil pada tipe tanggal.

## Bagian 5. Pasang online (opsional)

Engine (Python) tidak cocok dijalankan sebagai fungsi serverless Vercel karena melatih model beberapa detik. Pakai layanan container (Docker).

1. Unggah folder ke GitHub (repositori **Private**): `git init && git add . && git commit -m "CANGKIRA" && git branch -M main && git remote add origin https://github.com/USERNAME/cangkira.git && git push -u origin main`.
2. **Engine:** deploy `engine/` (ada `Dockerfile`) ke layanan container pilihan Anda (Render, Railway, Fly.io, dsb.; cek paket gratis dan batasnya). Isi variabel: `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `ALLOWED_ORIGINS=https://domain-web-anda.vercel.app`. **Hasil:** `https://alamat-engine/api/health` menampilkan `{"status":"ok","mode":"supabase","login":true}`.
3. **Web:** di vercel.com impor repositori, atur *Root Directory* ke `web-source`, isi `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_ENGINE_URL=https://alamat-engine`, lalu Deploy.
4. Buka alamat Vercel dan uji login dua peran.

## Bagian 6. Kit Big Data (RPS Big Data)

Folder `bigdata_kit/` terpisah dari web. Isinya latihan Hadoop, Spark, Kafka. Baca `bigdata_kit/README.md` untuk perintah per minggu dan status uji tiap komponen. Basis data produksi web adalah **Supabase**. MongoDB hanya dipakai untuk latihan minggu 9-10 di Docker lokal (gratis, tanpa Atlas); jika dosen menerima PostgreSQL/Supabase sebagai NoSQL-relasional pengganti, tanyakan dulu.

### Menjalankan dari web (mode lokal, akun Admin)

1. Pasang **Java 11 atau 17**.
2. Jalankan `jalankan.sh` / `JALANKAN_WINDOWS.bat` sekali, lalu hentikan.
3. Dari folder `cangkira_web/engine`: `.venv\Scripts\activate` (Mac/Linux: `source .venv/bin/activate`), lalu `pip install -r requirements-bigdata.txt`.
4. Jalankan aplikasi lagi, buka menu **Big Data**, klik **Jalankan** (mulai dari "Siapkan data").

Sudah diuji di Linux, belum di Windows. Di Windows, MapReduce dan Spark SQL dapat gagal karena Hadoop memerlukan `winutils.exe`; bila gagal, jalankan lewat WSL (Ubuntu). HDFS dan Kafka tetap memerlukan Docker dan tidak dijalankan dari web.

## Bagian 7. Susun tugas sesuai RPS

Buka `docs/PEMETAAN_RPS.md`. Untuk tiap minggu tertulis: tuntutan RPS, bukti yang sudah ada di proyek, dan yang masih harus Anda kerjakan sendiri.

Urutan kerja yang disarankan:

1. Konfirmasi ke dosen dan mitra: nama CANGKIRA, fitur, dan pertanyaan terbuka di `docs/CATATAN_AUDIT.md`.
2. Baca `docs/SRS.md` dan `docs/SDD.md`; sesuaikan dengan hasil diskusi mitra (isi nama tim, nomor dokumen, tanggal).
3. Gambar ulang diagram dengan alat bantu yang diminta RPS minggu 4 (draw.io/StarUML); sumber Mermaid ada di dokumen sebagai acuan.
4. Jalankan seluruh tes (`pytest`) dan lengkapi UAT di `docs/PENGUJIAN.md` bersama mitra.
5. Presentasikan desain ke mitra (RPS ADPL minggu 10); isi berita acara di `docs/PENGUJIAN.md` bagian akhir dan minta tanda tangan.
6. Siapkan demo (RPS minggu 14-16): skenario demo 10 menit ada di `docs/PEMETAAN_RPS.md`.

## Kalau ada masalah

| Gejala | Periksa |
|---|---|
| "Engine tidak dapat dihubungi" | Engine hidup di port 8000? `VITE_ENGINE_URL` benar? |
| Layar putih setelah build | `engine/web/` ada? Jalankan ulang `npm run build` |
| "Sesi tidak sah" | `SUPABASE_URL` dan `SUPABASE_ANON_KEY` di engine sama dengan project web |
| Pengurus terlihat sebagai admin | Tabel `profiles` memuat baris dengan `role` yang benar |
| Pelatihan lama | Normal: ±15 detik per komoditas per horizon |
| Galat CORS | `ALLOWED_ORIGINS` memuat alamat web persis (tanpa garis miring akhir) |
