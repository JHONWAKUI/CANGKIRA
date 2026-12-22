# Kit Big Data CANGKIRA (RPS Big Data minggu 1-16)

Latihan Hadoop, Spark, Kafka, dan basis data NoSQL memakai data harga CANGKIRA. **Basis data produksi web adalah Supabase**; folder `mongodb/` hanya untuk latihan minggu 9-10.

**Catatan jujur:** data hanya 1.400 baris (8.400 baris long). Itu *bukan* Big Data. Kit ini mendemonstrasikan arsitektur dan API yang sama yang dipakai pada data besar. Untuk benar-benar besar, ganti sumber dengan PIHPS semua provinsi/harian bertahun-tahun atau data sintetis hasil replikasi berpenanda jelas.

## Persiapan

```bash
python -m venv .venv && source .venv/bin/activate
pip install pyspark==3.5.3 pandas openpyxl scikit-learn pytest mongomock kafka-python pymongo
# Java 11/17 wajib untuk Spark dan MapReduce:  java -version
python 00_siapkan_data.py        # membuat data_bigdata/*.csv, *.jsonl
```

## Status uji (diukur di sandbox tanpa Docker, tanpa Kafka/Mongo/HDFS sungguhan)

| Komponen | Status | Bukti |
|---|---|---|
| Penyiapan data | **Teruji** | `data_bigdata/` (8.400 baris, 5.982 berharga, 2.418 kosong) |
| MapReduce WordCount dan AvgHargaBulanan | **Teruji** mode lokal (LocalJobRunner), hasil sama dengan pandas | `mapreduce/contoh_log.txt`, `contoh_output*/` |
| Spark RDD, paired RDD, cache, broadcast, accumulator | **Teruji** | `spark/contoh_output_01_rdd.txt` |
| Spark SQL dan Parquet | **Teruji** | `spark/contoh_output_02_sql.txt`, `hasil_parquet/` |
| MLlib (Ridge, GBT, Gabungan) | **Teruji** | `spark/hasil_mllib.json` |
| Pipeline end-to-end (CSV ke Spark ke MLlib ke JSON), horizon 4 | **Teruji** (152 detik) | `spark/hasil_e2e.json` |
| Streaming (logika agregasi, sumber lokal) | **Teruji** | `streaming/uji_streaming_lokal.py` |
| MongoDB CRUD | **Teruji hanya dengan mongomock** (server MongoDB asli belum dicoba) | `mongodb/contoh_output_*.txt` |
| HDFS, YARN, Docker Compose | **Belum diuji** (tidak ada Docker di sandbox); berkas dilengkapi untuk Anda jalankan | `hdfs/` |
| Kafka + Zookeeper, producer, Spark Structured Streaming dari Kafka, DStream | **Belum diuji** terhadap broker asli | `streaming/` |
| Tes otomatis kit | **13 lulus** (`pytest tests`) | |

### Hasil MLlib (MAPE %, rata-rata 6 komoditas, 4 titik uji digeser 12 minggu)

| Model | 4 minggu | 12 minggu |
|---|---|---|
| Naive | 8,5 | 14,2 |
| Ridge | 8,2 | 16,6 |
| GBT | 11,2 | 19,2 |
| Gabungan | 8,7 | 13,2 |

Angka ini memakai hanya **4 titik uji**, sedangkan tabel di web (README utama) memakai 11 titik; keduanya tidak boleh dibandingkan langsung. Pada 4 titik itu, Gabungan unggul di 12 minggu, tetapi di 4 minggu Ridge sedikit lebih baik. Sampel sekecil itu tidak cukup untuk menyimpulkan pemenang.

## Peta minggu RPS ke berkas

| Minggu | Materi RPS | Berkas | Perintah |
|---|---|---|---|
| 1 | Pengenalan Big Data (5V), HDFS, YARN, konsep MapReduce | Dokumen ini + `00_siapkan_data.py` (bahan diskusi 5V pada data harga) | `python 00_siapkan_data.py` |
| 2 | Praktikum HDFS: single-node, mkdir/put/get/ls/cat/rm, Web UI | `hdfs/docker-compose.yml`, `hdfs/perintah_hdfs.sh` | `docker compose -f hdfs/docker-compose.yml up -d` lalu `bash hdfs/perintah_hdfs.sh` (belum diuji) |
| 3 | MapReduce bagian 1: Mapper, Reducer, Driver, Writable (WordCount) | `mapreduce/WordCount.java` | `cd mapreduce && ./bangun_dan_jalankan_lokal.sh` |
| 4 | MapReduce bagian 2: kompilasi, JAR, `hadoop jar`, log dan debugging | `mapreduce/AvgHargaBulanan.java`, `Makefile`, `contoh_log.txt` | skrip yang sama; di klaster: `hdfs/jalankan_mapreduce_di_cluster.sh` |
| 5 | Spark dan RDD dasar | `spark/01_rdd.py` | `python spark/01_rdd.py` |
| 6 | RDD lanjut: paired RDD, reduceByKey vs groupByKey, cache, broadcast, accumulator | `spark/01_rdd.py` (bagian minggu 6) | sama |
| 7 | Spark SQL: DataFrame, JSON/Parquet/CSV, groupBy/agg/join, SQL | `spark/02_sql.py` | `python spark/02_sql.py` |
| 8 | UTS | (ujian) | - |
| 9 | NoSQL: CAP, SQL vs NoSQL, tipe NoSQL (Cassandra **tidak** dibahas di kit ini) | `mongodb/skema_koleksi.js` | baca dan jelaskan pilihan skema |
| 10 | Praktikum MongoDB: CRUD, filter, proyeksi | `mongodb/crud_demo.py`, `crud_demo.mongosh.js` | `python mongodb/crud_demo.py --tiruan` (Mongo asli: tanpa `--tiruan`) |
| 11 | Streaming dan Kafka (arsitektur), DStream | `streaming/dstream_harga.py`, `agregasi_stream.py` | `python streaming/uji_streaming_lokal.py` |
| 12 | Praktikum Spark Streaming + Kafka (Zookeeper, topic, producer) | `streaming/buat_topic.sh`, `producer_kafka.py`, `spark_streaming_kafka.py` | `docker compose up -d` lalu skrip (belum diuji) |
| 13 | Pengantar MLlib: Pipeline, Transformer, Estimator, Evaluator | `spark/model_mllib.py` | baca kode |
| 14 | Praktikum MLlib: VectorAssembler, regresi, fit/transform, evaluasi | `spark/03_mllib.py`, `pembanding_sklearn.py` | `python spark/03_mllib.py` (±20 menit) |
| 15 | Proyek akhir: Kafka, Spark Streaming, MLlib, NoSQL | `pipeline_end_to_end.py` | `python pipeline_end_to_end.py --tanpa-kafka --tanpa-mongo --horizon 4` |
| 16 | Presentasi dan demo proyek | web CANGKIRA + kit | skenario demo di `cangkira_web/docs/PEMETAAN_RPS.md` |

Pemetaan minggu disusun dari RPS Big Data (kode 5520203134) yang dilampirkan; kolom Materi meringkas isi RPS.

## Menjalankan klaster Docker (belum diuji di sini)

```bash
docker compose -f hdfs/docker-compose.yml up -d
bash hdfs/perintah_hdfs.sh              # mkdir, put, ls, cat di HDFS; UI http://localhost:9870
bash hdfs/jalankan_mapreduce_di_cluster.sh
```

Jika layanan gagal naik, cek `docker compose logs <nama-layanan>`; versi image di berkas compose mungkin perlu disesuaikan dengan Docker Anda.

## Menghubungkan ke Supabase (opsional)

Keluaran `spark/hasil_e2e.json` bisa dimuat ke tabel `forecast_results` Supabase lewat skrip sederhana yang memakai `DATABASE_URL`, tetapi struktur tabelnya berbeda (web menyimpan prakiraan per komoditas lewat engine). Cara paling aman untuk tugas: tampilkan keduanya berdampingan (hasil Spark vs hasil engine) dan jelaskan bahwa web memakai scikit-learn karena datanya kecil.
