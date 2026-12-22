# Pemetaan RPS ke Bukti di Proyek CANGKIRA

Dua RPS Universitas Negeri Surabaya, S1 Teknik Informatika: **Analisis dan Desain Perangkat Lunak** (5520203138, 3 sks) dan **Big Data** (5520203134, 3 sks). Satu proyek (CANGKIRA) dipakai sebagai studi kasus untuk keduanya.

Kolom **Status**: ✅ ada dan teruji · 🟡 ada tetapi perlu Anda lengkapi/validasi · ⬜ harus Anda kerjakan sendiri (tidak bisa digantikan kode). Bukti yang tertulis adalah berkas yang benar-benar ada di paket.

## A. Analisis dan Desain Perangkat Lunak

| Mg | Sub-CPMK (ringkas) | CPMK | Bukti di proyek | Status | Yang masih harus Anda lakukan |
|---|---|---|---|---|---|
| 1 | Kontrak kuliah, pengantar analisis dan desain | 4 | - | ⬜ | Keaktifan kelas |
| 2 | Jenis dan level kebutuhan; menyusun SRS (fungsional utama) | 5 | `docs/SRS.md` bagian 3 (F1-F6, N1-N5, level User/System/Software) | 🟡 | Validasi daftar kebutuhan dengan mitra, tambah yang terlewat |
| 3 | Pemodelan, use case scenario dan use case diagram | 1 | `SRS.md` bagian 5 (diagram + skenario UC-02, UC-06) | 🟡 | Tulis skenario UC lain (UC-01, 03, 04, 05, 07, 08, 09) |
| 4 | Implementasi use case scenario dan diagram | 10 | Sama; diagram Mermaid sebagai acuan | 🟡 | Gambar ulang di alat yang diminta dosen dan kumpulkan sebagai tugas |
| 5 | Activity diagram dan Data Flow Diagram | 11 | `SDD.md` bagian 2 (activity), bagian 3 (DFD level 0 dan 1, tabel proses) | 🟡 | Gambar ulang dengan notasi Gane-Sarson/Yourdon sesuai kuliah |
| 6 | Pemodelan data: conceptual, logical, physical, ERD, kamus data | 12 | `SDD.md` bagian 4 (ERD Crow's Foot, kamus data), `supabase/00_ALL_IN_ONE.sql`, `engine/schema_sqlite.sql` | 🟡 | Tambah ERD conceptual (tanpa atribut) dan perhalus kamus data |
| 7 | Dokumentasi SRS dan SDD | 6 | `SRS.md`, `SDD.md`, matriks keterlacakan (SDD bagian 7) | 🟡 | Isi sampul (nama tim, nomor dokumen), proofread |
| 8 | UTS | - | - | ⬜ | Belajar materi minggu 1-7 |
| 9 | Arsitektur dan antarmuka perangkat lunak | 7 | `SDD.md` bagian 1 (arsitektur berlapis, pola Repository dan Strategy), bagian 5-6; web berjalan sebagai prototipe | 🟡 | Buat mockup/wireframe tambahan bila diminta |
| 10 | Komunikasi kesepakatan desain ke customer | 2 | Draf SDD + aplikasi demo; templat berita acara di `PENGUJIAN.md` | ⬜ | Presentasi ke mitra BUMDes/kelompok tani, catat masukan, tanda tangan berita acara |
| 11-13 | Implementasi sesuai perancangan (instalasi lingkungan, pembangunan bertahap) | 8 | Seluruh kode `engine/` dan `web-source/`, `PANDUAN_LANGKAH.md`, CI GitHub Actions | ✅ | Catat progres per minggu (commit Git) sebagai bukti |
| 14-15 | Pengujian perangkat lunak (matriks CPMK menempatkan CPMK-9 di minggu 14-15) | 9 | `PENGUJIAN.md`, 15 tes pytest lulus, hasil performa | 🟡 | Lakukan UAT dengan pengguna nyata dan isi formulir |
| 16 | Presentasi hasil proyek (UAS) | 3 | Aplikasi, skenario demo di bawah | ⬜ | Susun slide dan latihan |

Catatan RPS: baris minggu 14-15 menyebut "menyusun presentasi" pada kolom Sub-CPMK, tetapi matriks CPMK menandai pengujian (CPMK-9). Konfirmasi ke dosen mana yang dinilai.

## B. Big Data

| Mg | Materi RPS | CPMK | Bukti | Status | Yang masih harus Anda lakukan |
|---|---|---|---|---|---|
| 1 | Karakteristik 5V, HDFS, YARN, MapReduce (konsep) | 1 | `bigdata_kit/README.md`, bagian 5V di bawah | 🟡 | Siapkan analisis 5V untuk data harga (contoh di bawah) |
| 2 | Praktikum HDFS (single-node, perintah dasar, Web UI) | 2 | `hdfs/docker-compose.yml`, `perintah_hdfs.sh` | 🟡 belum diuji di Docker | Jalankan di laptop Anda, tangkap layar Web UI :9870 |
| 3 | MapReduce bagian 1 (WordCount, Mapper/Reducer/Driver) | 2 | `mapreduce/WordCount.java`, log dan hasil | ✅ lokal | - |
| 4 | MapReduce bagian 2 (kompilasi, JAR, `hadoop jar`, log) | 2 | `AvgHargaBulanan.java`, `cangkira-mr.jar`, `contoh_log.txt`; hasil sama dengan pandas | ✅ lokal / 🟡 klaster | Jalankan di klaster Docker |
| 5 | Spark dan RDD dasar | 4 | `spark/01_rdd.py` + keluaran | ✅ | - |
| 6 | RDD lanjut (paired, cache, broadcast, accumulator) | 4 | `spark/01_rdd.py` | ✅ | - |
| 7 | Spark SQL | 3 | `spark/02_sql.py` + Parquet | ✅ | - |
| 8 | UTS | - | - | ⬜ | Catatan: teks RPS minggu 8 berbunyi "memahami kejahatan dalam penggunaan komputer dan internet", tampaknya salah salin; tanyakan materinya |
| 9 | NoSQL: CAP, tipe NoSQL | 3 | `mongodb/skema_koleksi.js` | 🟡 | Cassandra tidak dicakup |
| 10 | Praktikum MongoDB CRUD | 4 | `mongodb/crud_demo.py`, `.mongosh.js` | 🟡 teruji dengan mongomock | Jalankan di Mongo lokal (Docker `mongo:7`) |
| 11 | Streaming dan Kafka (konsep) | 3 | `streaming/dstream_harga.py` | ✅ logika | - |
| 12 | Praktikum Spark Streaming + Kafka | 5 | `streaming/*` | 🟡 belum diuji dengan broker | Jalankan dengan Docker Compose |
| 13 | Pengantar MLlib | 3 | `spark/model_mllib.py` | ✅ | - |
| 14 | Praktikum MLlib | 3 | `spark/03_mllib.py`, `hasil_mllib.json` | ✅ | - |
| 15 | Proyek akhir (pipeline end-to-end) | 3 | `pipeline_end_to_end.py`, web CANGKIRA | ✅ tanpa Kafka dan Mongo | Tambah Kafka dan Mongo bila dosen mewajibkan |
| 16 | Presentasi dan demo proyek | 3 | Semua | ⬜ | Slide dan latihan |

**Ketidaksesuaian dengan RPS yang harus Anda ketahui:** (1) RPS meminta NoSQL (MongoDB/Cassandra) pada alur akhir; web ini memakai Supabase (PostgreSQL) atas permintaan Anda, sedangkan MongoDB hanya di kit latihan. Tanyakan ke dosen apakah PostgreSQL boleh menggantikan bagian NoSQL pada proyek akhir. (2) Data 1.400 baris tidak memenuhi arti "Big Data". Jelaskan di presentasi bahwa ini simulasi arsitektur.

### Contoh analisis 5V untuk data harga (minggu 1 Big Data)

| V | Pada data CANGKIRA | Keterbatasan |
|---|---|---|
| Volume | 1.400 hari x 6 komoditas = 8.400 sel (5.982 berharga) | Sangat kecil; bukan skala Big Data |
| Velocity | Harga pasar diperbarui harian di PIHPS; diimpor manual berkala | Bukan real-time |
| Variety | Harga (numerik), cuaca (numerik), musim (kategori), profil wilayah (tabel resmi) | Semua tabular |
| Veracity | 2.418 sel kosong; harga dalam ribuan; harga eceran bukan harga petani | Dikelola lewat validasi impor dan tanpa interpolasi |
| Value | Perkiraan harga 4-12 minggu dan bulan promosi POC | Galat uji 12 minggu rata-rata 14,4% |

## C. Skenario demo 10 menit (minggu 14-16)

1. (1 mnt) Masalah mitra dan data: cabai/bawang berfluktuasi, harga acuan tidak tersedia di tingkat petani.
2. (1 mnt) Login sebagai Pengurus: lihat Dashboard; sebut peringatan data usang.
3. (2 mnt) Prakiraan cabai rawit merah 12 minggu: baca **rentang**, bukan satu angka; sebut galat uji 23,0% dan pembanding Naive 32,9%.
4. (1 mnt) Kalender POC: Desember tertinggi; jelaskan tiga faktor dan bahwa ini aturan penilaian.
5. (1 mnt) Login sebagai Admin: impor berkas bertanggal ganda (ditolak), lalu berkas valid.
6. (1 mnt) Evaluasi: tabel lima model; jujur bahwa pada 4 minggu Gabungan hampir sama dengan Naive.
7. (1 mnt) Unduh PDF untuk rapat kelompok tani.
8. (2 mnt) Arsitektur dan Big Data: tunjukkan diagram SDD, keluaran Spark/MapReduce, dan jelaskan batas skala data.
