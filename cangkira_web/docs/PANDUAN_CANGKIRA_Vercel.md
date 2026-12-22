# Panduan CANGKIRA: dari nol sampai online dan Power BI

Ikuti berurutan. Setiap tahap diakhiri **Cek**: kalau hasilnya tidak sama, jangan lanjut dulu. Perintah ditulis untuk Windows (PowerShell).

Panduan ini menggantikan `DEPLOY.md` dan `PANDUAN_LANGKAH.md` di proyek, yang belum lengkap dan sebagian sudah tidak cocok dengan kodenya.

## Peta alur

| Tahap | Yang dikerjakan | Hasil |
| --- | --- | --- |
| 0 | Siapkan akun dan aplikasi | Perangkat siap |
| 1 | Coba di laptop | Aplikasi jalan lokal |
| 2 | Supabase | Database dan login |
| 3 | GitHub | Kode tersimpan online |
| 4 | Vercel (proyek engine) | Engine (backend) online |
| 5 | Vercel (proyek web) | Web online |
| 6 | Isi data dan prakiraan | Aplikasi siap dipakai |
| 7 | Power BI | Laporan tersambung ke web |
| 8 | Uji akhir | Siap demo |

Susunannya: pengguna membuka **Vercel** (web), web memanggil **Vercel** (engine, proyek terpisah), engine membaca **Supabase** (database). Power BI membaca Supabase secara langsung.

## Lembar catatan

Salin nilai-nilai ini ke catatan pribadi sambil berjalan. **Jangan** unggah catatan ini ke GitHub.

| Kode | Isi | Didapat di |
| --- | --- | --- |
| A | Kata sandi database | Tahap 2 |
| B | Project URL Supabase | Tahap 2 |
| C | Publishable key (atau anon key) | Tahap 2 |
| D | Connection string Session pooler | Tahap 2 |
| E | Alamat engine Vercel | Tahap 4 |
| F | Alamat web Vercel | Tahap 5 |
| G | Kata sandi akun power\_bi | Tahap 7 |
| H | Tautan sematan laporan Power BI | Tahap 7 |

## Tahap 0. Persiapan

1. Pasang **Python 3.11** (centang *Add python.exe to PATH*), **Node.js 20 LTS**, **Git**, dan **VS Code**.
2. Buat akun **GitHub**, **Supabase**, **Vercel** (masuk pakai GitHub agar mudah), dan siapkan email kampus untuk Power BI.
3. Ekstrak `CANGKIRA_siap_online.zip`. Folder hasilnya **harus langsung berisi** `Dockerfile`, `cangkira_web`, dan `bigdata_kit`. Ini disebut **folder utama**.
4. Buka folder utama di VS Code, lalu menu Terminal > New Terminal.

**Cek:** `python --version`, `node --version`, dan `git --version` menampilkan nomor versi.

## Tahap 1. Coba di laptop

1. Klik dua kali `cangkira_web\JALANKAN_WINDOWS.bat`. Pemasangan pertama lama karena mengunduh pustaka.
2. Tunggu sampai muncul `Application startup complete`, lalu buka `http://localhost:8000`.
3. Masuk dengan `admin@cangkira.local` / `admin123` (akun Pengurus: `pengurus@cangkira.local` / `pengurus123`). Akun ini hanya untuk mode laptop.
4. Hentikan dengan `Ctrl+C`.

**Cek:** Dashboard menampilkan angka dan grafik. Peringatan data usang itu wajar, karena data awal berakhir Oktober 2026.

## Tahap 2. Supabase (database dan login)

### 2.1 Buat proyek

1. supabase.com > **New project**. Beri nama `cangkira`, pilih region **Southeast Asia (Singapore)**.
2. Buat *Database password* panjang yang hanya berisi **huruf dan angka** (simbol seperti `@` atau `#` bisa merusak connection string). Catat sebagai **A**.

### 2.2 Buat tabel

1. Menu **SQL Editor** > New query.
2. Buka `cangkira_web/supabase/00_ALL_IN_ONE.sql`, salin seluruh isinya, tempel, klik **Run**.

**Cek:** muncul *Success*, dan **Table Editor** berisi 12 tabel.

### 2.3 Buat akun pengguna

1. **Authentication** > pengaturan Sign In / Providers: matikan **Allow new users to sign up**.
2. **Authentication > Users > Add user > Create new user**. Buat dua akun (admin dan pengurus), centang **Auto Confirm User**.
3. Di SQL Editor, jalankan ini setelah mengganti emailnya:

```sql
update public.profiles set role = 'admin' where email = 'emailadmin@contoh.com';
select email, role from public.profiles;
```

**Cek:** satu akun `admin`, satu `pengurus`. Lakukan langkah ini **setelah** 2.2, karena profil dibuat otomatis oleh skrip tersebut.

### 2.4 Ambil kunci

1. **Project Settings** > Data API / API Keys: catat **Project URL** (**B**) dan **Publishable key** (**C**). Jika yang tersedia hanya *anon key*, pakai itu. **Jangan** pakai *secret* atau *service\_role*.
2. Tombol **Connect** (atas layar) > **Session pooler**: salin alamatnya, ganti `[YOUR-PASSWORD]` dengan **A** tanpa kurung siku. Catat sebagai **D**. Bentuknya:

```
postgresql://postgres.REFPROYEK:KATASANDI@aws-0-REGION.pooler.supabase.com:5432/postgres
```

Bagian `REFPROYEK` dipakai lagi di Tahap 7. Pakai Session pooler, bukan Direct connection, karena Direct memakai IPv6.

## Tahap 3. Unggah ke GitHub

1. github.com > **New repository** > nama `cangkira`, pilih **Private**, jangan centang README.
2. Di terminal **folder utama**, jalankan satu per satu:

```
git config --global user.name "Nama Anda"
git config --global user.email "email@anda.com"
git init
git add .
git status
git commit -m "CANGKIRA"
git branch -M main
git remote add origin https://github.com/USERNAME/cangkira.git
git push -u origin main
```

3. Saat `git status`, pastikan **tidak ada** berkas `.env`, `node_modules`, atau `.venv` dalam daftar.

**Cek:** halaman repositori menampilkan `Dockerfile`, `cangkira_web`, dan `bigdata_kit` di tingkat paling atas.

## Tahap 4. Engine di Vercel

Engine dijalankan Vercel sebagai container (Docker). Fitur ini masih **beta**, tetapi tersedia di paket gratis (Hobby). Engine dan web menjadi **dua proyek Vercel** dari satu repositori yang sama.

### 4.1 Siapkan Dockerfile.vercel

1. Di terminal **folder utama**, jalankan:

```
copy Dockerfile Dockerfile.vercel
git add Dockerfile.vercel
git commit -m "Dockerfile untuk Vercel"
git push
```

2. Buka `Dockerfile.vercel`, lihat baris `CMD` (atau skrip yang dipanggilnya) untuk mengetahui port. Jika port ditulis tetap, misalnya `--port 7860`, angka itu yang dipakai untuk `PORT` di bawah. Jika memakai `$PORT`, pakai `8000`.

Jika nanti `Dockerfile` diubah, salin lagi ke `Dockerfile.vercel`.

### 4.2 Buat proyek engine

1. vercel.com > **Add New > Project** > impor repositori `cangkira`.
2. **Project Name:** `cangkira-engine`. **Root Directory:** biarkan folder utama. **Framework Preset:** biarkan *Container* atau *Other*.
3. Tambahkan **Environment Variables**:

| Nama | Nilai |
| --- | --- |
| DATABASE\_URL | D |
| SUPABASE\_URL | B (tanpa garis miring akhir) |
| SUPABASE\_ANON\_KEY | C |
| ALLOWED\_ORIGINS | \* (sementara, diganti di Tahap 5) |
| BIGDATA\_ONLINE | 0 |
| PORT | sesuai 4.1 |

4. Klik **Deploy**. Build pertama lama karena memasang Java dan Spark.
5. Catat alamat **produksi** (`https://....vercel.app`) sebagai **E**. Jangan pakai alamat preview.

**Cek:** buka `E/api/health`, hasilnya `{"status":"ok","mode":"supabase","login":true}`. Di Supabase, tabel `prices` berisi **5982** baris.

Jika tabel `prices` masih kosong atau engine gagal menyala saat pertama kali, isi data dari laptop (cara di 6.2), lalu buka lagi `E/api/health`.

Batas paket Hobby yang perlu diingat:

- Memori 2 GB, dan satu permintaan paling lama **300 detik**.
- Engine tidur setelah sekitar 5 menit tanpa pengunjung. **Sebelum demo, buka `E/api/health` lebih dulu.**
- Berkas yang ditulis engine di server tidak permanen. Data tetap aman karena disimpan di Supabase.
- Unggahan berkas maksimal **4,5 MB**.
- Ada kuota bulanan, dan paket Hobby hanya untuk pemakaian non-komersial.

## Tahap 5. Web di Vercel

1. vercel.com > **Add New > Project** > impor lagi repositori `cangkira` (proyek **kedua**, misalnya `cangkira-web`).
2. **Root Directory:** klik Edit, pilih `cangkira_web/web-source`. **Framework Preset:** Vite.
3. Environment Variables:

| Nama | Nilai |
| --- | --- |
| VITE\_ENGINE\_URL | E (tanpa garis miring akhir) |
| VITE\_SUPABASE\_URL | B |
| VITE\_SUPABASE\_ANON\_KEY | C |

4. Klik **Deploy**, lalu catat alamat produksinya sebagai **F**.
5. Kembali ke proyek **cangkira-engine** > **Settings > Environment Variables**: ubah `ALLOWED_ORIGINS` menjadi **F** (tanpa garis miring akhir), simpan, lalu **Redeploy** engine.

**Cek:** buka **F**, muncul layar Masuk. Akun admin melihat semua menu. Akun pengurus tidak melihat Impor Data, Master Data, dan Evaluasi.

> Variabel `VITE_` ditanam saat build. **Setiap kali mengubahnya, lakukan Redeploy** di Vercel (Deployments > titik tiga > Redeploy).

## Tahap 6. Isi data dan buat prakiraan

### 6.1 Tambah data terbaru

Data awal sudah masuk otomatis, jadi tidak perlu diunggah ulang. Yang perlu ditambah adalah data **setelah 31 Oktober 2026**.

1. Ambil harga dari **PIHPS** dan cuaca dari **NASA POWER**.
2. Masuk sebagai admin > **Impor Data** > unduh template Excel > isi sheet `Data`.
3. Pilih berkas > **Unggah berkas** > konfirmasi.

**Cek:** riwayat impor bertambah dan rentang tanggal sesuai.

### 6.2 Latih model

Disarankan melatih model **dari laptop**, karena pelatihan 6 komoditas bisa melewati batas 300 detik di Vercel.

1. Buat berkas `cangkira_web/engine/.env` berisi `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY` (nilai D, B, C).
2. Buat berkas `cangkira_web/web-source/.env` berisi `VITE_SUPABASE_URL` dan `VITE_SUPABASE_ANON_KEY` (nilai B, C), lalu jalankan `npm install` dan `npm run build` di folder `web-source`.
3. Jalankan `JALANKAN_WINDOWS.bat`, masuk di `localhost:8000` dengan akun Supabase.
4. Menu **Prakiraan** > **Prakiraan semua komoditas** > konfirmasi. Jangan tutup tab sampai selesai.

Hasilnya tersimpan di Supabase dan langsung tampil di web online. Setelah itu coba **Unduh PDF** di web online.

## Tahap 7. Power BI

Power BI Desktop gratis (Windows). File proyeknya sudah jadi di `cangkira_web/powerbi`: filter tanggal, komoditas, musim, 5 KPI, grafik tren, grafik batang, dan tabel ringkasan, dengan warna web.

**Syarat menyematkan ke web:** akun Power BI harus **email kampus atau kantor** (Gmail ditolak), lisensi Free cukup, dan admin organisasi harus mengizinkan *Publish to web*. Coba dulu 7.4 sebelum mengandalkannya untuk demo.

### 7.1 Buka dashboard

1. Pasang **Power BI Desktop** dari Microsoft Store.
2. Klik dua kali `cangkira_web\powerbi\CANGKIRA.pbip`. Jika ditolak: File > Options > Preview features > aktifkan *Power BI Project (.pbip)* dan *enhanced report format (PBIR)*, lalu buka ulang.
3. Klik **Refresh**. Data awal (5982 baris, sampai Oktober 2026) sudah tertanam, jadi belum perlu Supabase.
4. Untuk `.pbix`: **File > Save as** > pilih tipe *.pbix*.

**Cek:** KPI, grafik, dan tabel terisi. Pilih satu komoditas, lalu cocokkan *Terakhir* dengan Dashboard web.

### 7.2 Buat akun baca saja di Supabase

1. Buka `cangkira_web/supabase/02_power_bi.sql`, salin ke SQL Editor, ganti `GANTI_KATA_SANDI_PANJANG` dengan sandi baru (**G**), lalu **Run** sekali.

**Cek:** `select count(*) from laporan.harga;` menghasilkan 5982 atau lebih.

### 7.3 Ganti ke data Supabase

1. Unduh sertifikat: Supabase > Database Settings > SSL Configuration. Ubah akhiran berkas menjadi `.cer`, klik dua kali > Install Certificate > Local Machine > **Trusted Root Certification Authorities**.
2. Di Power BI: **Transform data > Edit parameters**. Isi `Server` dengan `aws-...pooler.supabase.com:5432` (ambil dari D), klik Apply changes.
3. Saat diminta masuk, pilih tab **Database**: User `power_bi.REFPROYEK`, password **G**.

**Cek:** Refresh berhasil dan tanggal terakhir sama dengan web. Jika muncul galat *Formula.Firewall*: File > Options > Current file > Privacy > abaikan level privasi.

### 7.4 Terbitkan

1. **Home > Publish** > pilih *My workspace*.
2. Di app.powerbi.com buka laporan > **File > Embed report > Publish to web** > salin tautan `https://app.powerbi.com/view?r=...` (**H**).

*Publish to web* membuat laporan **terbuka untuk siapa pun** yang punya tautan. Jika menu itu tidak ada atau diminta menghubungi admin, pakai *Embed report > Website or portal* (tautan `reportEmbed`); penonton harus login Power BI dan biasanya perlu lisensi Pro. Untuk demo tanpa itu, tunjukkan dashboard dari Power BI Desktop.

### 7.5 Tautkan ke web

1. Vercel > proyek **web** > Settings > Environment Variables: tambah `VITE_POWERBI_URL` = **H**. Hapus `VITE_DATASTUDIO_URL` bila pernah dibuat.
2. **Redeploy**.

**Cek:** laporan tampil di bagian bawah Dashboard, dan menu **Power BI** di sidebar membukanya.

### 7.6 Memperbarui data

Setelah impor data baru di web: buka file di Power BI Desktop > **Refresh** > **Publish** (timpa). Refresh otomatis di layanan Power BI tidak dibahas di sini dan belum diuji.

## Tahap 8. Uji akhir

| No | Uji | Harus terjadi | Lulus |
| --- | --- | --- | --- |
| 1 | E/api/health | mode supabase |  |
| 2 | Login admin | semua menu tampil |  |
| 3 | Login pengurus | tanpa Impor, Master, Evaluasi |  |
| 4 | Unggah berkas bertanggal ganda | ditolak |  |
| 5 | Prakiraan | grafik dan tabel muncul |  |
| 6 | Unduh PDF | berkas terbuka |  |
| 7 | Buka di ponsel | menu geser berfungsi |  |
| 8 | Power BI | laporan tampil di Dashboard |  |

## Jika ada masalah

| Gejala | Penyebab dan solusi |
| --- | --- |
| Web: engine tidak dapat dihubungi | Engine sedang bangun (buka E/api/health, tunggu), atau VITE\_ENGINE\_URL salah. Perbaiki lalu Redeploy |
| Galat CORS | ALLOWED\_ORIGINS harus sama persis dengan F, tanpa garis miring akhir |
| Sesi tidak sah | B dan C di proyek engine berbeda dengan di proyek web |
| Log engine: password authentication failed | Sandi di D salah. Reset di Supabase, perbarui DATABASE\_URL |
| Admin terlihat sebagai pengurus | Ulangi SQL di 2.3, tunggu 1 menit, login ulang |
| Engine: out of memory atau timeout (504) | Pastikan BIGDATA_ONLINE=0, latih dari laptop (6.2) |
| Engine: 502 atau tidak menyala | PORT tidak sama dengan port di Dockerfile.vercel (4.1) |
| Unggah gagal (413) | Berkas lebih dari 4,5 MB, pecah menjadi beberapa berkas |
| Build web gagal | Root Directory belum cangkira\_web/web-source |
| Supabase tidak merespons setelah lama tidak dipakai | Proyek gratis dijeda. Buka dashboard, klik Restore |
| Power BI gagal tersambung | Periksa username, port 5432, sertifikat (7.3), dan sandi G |

## Yang sudah dan belum diuji

**Sudah diuji** (23 Desember 2026): 16 tes otomatis lulus; build web berhasil; kedua berkas SQL dan engine berjalan di PostgreSQL 16 dengan login tiruan, termasuk impor, latih 6 komoditas, PDF, dan akun baca saja. Memori engine memuncak sekitar 300 MB.

**Belum diuji:** deploy sungguhan di Supabase dan Vercel (termasuk engine sebagai container, port, dan pengisian data awal di Vercel), serta serta seluruh Tahap 7: file `.pbip` hanya lolos pemeriksaan skema resmi Microsoft, **belum pernah dibuka di Power BI Desktop**, dan rumus DAX belum dijalankan. Nama menu di layanan tersebut juga bisa sedikit berbeda.

HDFS, Kafka, dan server MongoDB tidak ikut online. Cara menjalankannya ada di `bigdata_kit/README.md`.
