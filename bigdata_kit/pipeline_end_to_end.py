"""Praktikum minggu 15: pipeline Big Data end-to-end CANGKIRA.

  data harga (CSV / topic Kafka) -> Spark (bersihkan, deret mingguan) -> MLlib (Ridge + GBT, gabungan) -> MongoDB / JSON

Mode:
  --tanpa-kafka   baca CSV langsung (default bila tidak memilih --kafka)
  --kafka SERVER  baca semua pesan topic 'harga' (producer harus sudah mengirim semua baris; BELUM diuji di sini)
  --tanpa-mongo   simpan ke spark/hasil_e2e.json saja
  --mongo-tiruan  simpan ke mongomock (menguji logika penyimpanan tanpa server)
  (tanpa kedua opsi Mongo) simpan ke MongoDB di MONGODB_URI atau localhost:27017
  --horizon N     jumlah minggu diramal (default 12). Pelatihan ~30 detik per horizon pada laptop 2 inti.

Pakai: python pipeline_end_to_end.py --tanpa-kafka --tanpa-mongo --horizon 4
"""
import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

AKAR = Path(__file__).resolve().parent
sys.path.insert(0, str(AKAR / "spark"))
sys.path.insert(0, str(AKAR / "mongodb"))

from pyspark.sql import functions as F

from deret import baca_harga, deret_mingguan
from model_mllib import ramal_akhir, tabel_fitur
from umum import DATA, buat_spark

ap = argparse.ArgumentParser()
ap.add_argument("--tanpa-kafka", action="store_true")
ap.add_argument("--kafka", default=None, help="alamat broker, mis. localhost:9092")
ap.add_argument("--tanpa-mongo", action="store_true")
ap.add_argument("--mongo-tiruan", action="store_true")
ap.add_argument("--horizon", type=int, default=12)
ap.add_argument("--keluar", default=str(AKAR / "spark" / "hasil_e2e.json"))
a = ap.parse_args()
t0 = time.time()
spark = buat_spark("cangkira-e2e", partisi=2)

# 1. INGESTION
if a.kafka and not a.tanpa_kafka:
    from pyspark.sql.types import DoubleType, StringType, StructField, StructType
    skema = StructType([StructField("tanggal", StringType()), StructField("komoditas", StringType()), StructField("harga_rp", DoubleType())])
    mentah = (spark.read.format("kafka").option("kafka.bootstrap.servers", a.kafka).option("subscribe", "harga")
              .option("startingOffsets", "earliest").load())
    harga = (mentah.select(F.from_json(F.col("value").cast("string"), skema).alias("j")).select("j.*")
             .withColumn("tanggal", F.to_date("tanggal")))
    sumber = f"Kafka {a.kafka}"
else:
    harga = baca_harga(spark, str(DATA / "harga_long.csv"))
    sumber = "CSV data_bigdata/harga_long.csv"
n_baris = harga.count()
print(f"[1] Ingestion dari {sumber}: {n_baris} baris")

# 2. PEMROSESAN (Spark SQL/DataFrame)
mingguan = deret_mingguan(harga).cache()
n = mingguan.select(F.max("idx")).first()[0] + 1
komoditas = [r[0] for r in mingguan.select("komoditas").distinct().orderBy("komoditas").collect()]
terakhir = {r["komoditas"]: r for r in mingguan.filter(F.col("idx") == n - 1).collect()}
print(f"[2] Deret mingguan: {n} minggu x {len(komoditas)} komoditas")

# 3. MODEL (MLlib)
hasil = []
for h in range(1, a.horizon + 1):
    tbl = tabel_fitur(mingguan, h)
    for k in komoditas:
        pr, pg = ramal_akhir(tbl, k, h, n)
        b = terakhir[k]["harga"]
        tgl = terakhir[k]["minggu"] + dt.timedelta(weeks=h)
        hasil.append({"commodity_id": k, "horizon": h, "target_date": str(tgl), "base_price": round(b),
                      "ridge": round(b * (1 + pr)), "gbt": round(b * (1 + pg)), "yhat": round(b * (1 + (pr + pg) / 3))})
    tbl.unpersist()
    print(f"[3] horizon {h}/{a.horizon} selesai ({time.time() - t0:.0f} dtk)", flush=True)

run_id = "e2e-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
ringkas = {"run_id": run_id, "created_at": dt.datetime.now().isoformat(timespec="seconds"), "sumber": sumber,
           "baris_masukan": n_baris, "minggu": n, "data_sampai": str(max(r["minggu"] for r in terakhir.values())),
           "engine": f"spark-mllib {spark.version}", "horizon": a.horizon}
spark.stop()

# 4. PENYIMPANAN
if a.tanpa_mongo:
    Path(a.keluar).write_text(json.dumps({"model_run": ringkas, "forecasts": hasil}, ensure_ascii=False, indent=2), encoding="utf-8")
    tujuan = f"JSON {a.keluar}"
else:
    from koneksi import dapatkan_db
    from muat_ke_mongo import siapkan_indeks
    db = dapatkan_db("cangkira", tiruan=a.mongo_tiruan)
    siapkan_indeks(db)
    db.model_runs.insert_one(dict(ringkas, created_at=dt.datetime.now()))
    db.forecasts.insert_many([dict(d, run_id=run_id) for d in hasil])
    tujuan = f"MongoDB{' (mongomock)' if a.mongo_tiruan else ''}: forecasts={db.forecasts.count_documents({'run_id': run_id})}"
print(f"[4] Disimpan ke {tujuan}")
print(f"Selesai dalam {time.time() - t0:.0f} dtk. Contoh:", hasil[0])
