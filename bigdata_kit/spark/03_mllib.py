"""Praktikum minggu 13-14: Pipeline Machine Learning dengan Spark MLlib (regresi harga mingguan).

Meniru rancangan model CANGKIRA (pipeline.py, scikit-learn) memakai Spark MLlib:
  * Fitur  : rasio lag 1,2,3,4,8,12 minggu, rata-rata 8 dan 26 minggu, pola tahun sebelumnya, sin/cos minggu ISO.
  * Target : y[t+h]/y[t] - 1 untuk tiap horizon h = 1..12 (satu model per horizon, per komoditas).
  * Model  : Pipeline(VectorAssembler -> LinearRegression Ridge) dan Pipeline(VectorAssembler -> GBTRegressor).
  * Gabungan: harga akhir * (1 + (0 + ridge + gbt) / 3)  -> rata-rata Naive (0), Ridge, GBT.
  * Evaluasi: rolling-origin, 52 minggu uji, titik ramal digeser tiap 4 minggu; model hanya melihat data sebelum titik ramal.
  * MAPE "4 minggu" / "12 minggu" = rata-rata galat persentase pada horizon 1..4 / 1..12 (definisi sama dgn pipeline.py).

PERBEDAAN DENGAN scikit-learn (dilaporkan apa adanya, angka TIDAK dipaksa sama):
  * Ridge Spark: regParam = alpha/n (alpha=1), standardization=False, supaya setara dengan sklearn Ridge(alpha=1).
  * GBTRegressor Spark tidak punya loss 'huber' (hanya squared/absolute) dan pohon pertamanya berbobot 1,0
    (sklearn memulai dari rata-rata dan memakai learning rate pada semua pohon). Dipakai lossType='squared'.

Pakai: python spark/03_mllib.py [--langkah 4] [--origin-maks N] [--paralel 3]
Keluaran: spark/hasil_mllib.json
"""
import argparse
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor

from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import GBTRegressor, LinearRegression
from pyspark.sql import Window
from pyspark.sql import functions as F

from deret import baca_harga, deret_mingguan
from umum import AKAR, DATA, buat_spark

H = 12
FITUR = ["l1", "l2", "l3", "l4", "l8", "l12", "m8", "m26", "musim", "sin_w", "cos_w"]

ap = argparse.ArgumentParser()
ap.add_argument("--langkah", type=int, default=4, help="jarak antar titik ramal (minggu)")
ap.add_argument("--origin-maks", type=int, default=0, help="batasi jumlah titik ramal (0 = semua)")
ap.add_argument("--paralel", type=int, default=3, help="jumlah komoditas yang dilatih bersamaan")
ap.add_argument("--keluar", default=str(AKAR / "spark" / "hasil_mllib.json"))
arg = ap.parse_args()

spark = buat_spark("cangkira-mllib", partisi=2)
mingguan = deret_mingguan(baca_harga(spark, str(DATA / "harga_long.csv"))).cache()
n = mingguan.select(F.max("idx")).first()[0] + 1
komoditas = [r[0] for r in mingguan.select("komoditas").distinct().orderBy("komoditas").collect()]
print(f"Deret mingguan: {n} minggu x {len(komoditas)} komoditas")


def tabel_fitur(h: int):
    """Tabel fitur + target untuk horizon h (semua komoditas), di-cache."""
    w = Window.partitionBy("komoditas").orderBy("idx")
    y = F.col("harga")
    d = mingguan
    for k in (1, 2, 3, 4, 8, 12):
        d = d.withColumn(f"l{k}", F.lag("harga", k).over(w) / y)
    d = d.withColumn("m8", F.avg("harga").over(w.rowsBetween(-7, 0)) / y)
    d = d.withColumn("m26", F.avg("harga").over(w.rowsBetween(-25, 0)) / y)
    d = d.withColumn("musim", F.when(F.col("idx") >= 52, F.lag("harga", 52 - h).over(w) / F.lag("harga", 52).over(w)).otherwise(F.lit(1.0)))
    pekan = F.weekofyear(F.date_add(F.col("minggu"), 7 * h))
    d = d.withColumn("sin_w", F.sin(2 * math.pi * pekan / 52)).withColumn("cos_w", F.cos(2 * math.pi * pekan / 52))
    d = d.withColumn("target", F.lead("harga", h).over(w) / y - 1)
    return d.filter(F.col("idx") >= 26).select("komoditas", "idx", "harga", "target", *FITUR).cache()


def pipeline_ridge(jumlah_baris: int):
    lr = LinearRegression(featuresCol="fitur", labelCol="target", elasticNetParam=0.0,
                          regParam=1.0 / jumlah_baris, standardization=False, solver="normal")
    return Pipeline(stages=[VectorAssembler(inputCols=FITUR, outputCol="fitur"), lr])


def pipeline_gbt():
    gbt = GBTRegressor(featuresCol="fitur", labelCol="target", maxIter=60, maxDepth=2, stepSize=0.05,
                       lossType="squared", seed=0)
    return Pipeline(stages=[VectorAssembler(inputCols=FITUR, outputCol="fitur"), gbt])


origin = list(range(n - 52, n - H + 1, arg.langkah))
if arg.origin_maks:
    origin = origin[:arg.origin_maks]
print("Titik ramal (origin):", origin)

t0 = time.time()
tabel = {h: tabel_fitur(h) for h in range(1, H + 1)}
for h in tabel:
    tabel[h].count()     # materialisasi cache


def kerjakan(kom: str):
    """Latih dan ramal semua (origin, horizon) untuk satu komoditas. Mengembalikan daftar baris hasil."""
    hasil = []
    harga = {r.idx: r.harga for r in mingguan.filter(F.col("komoditas") == kom).collect()}
    for o in origin:
        for h in range(1, H + 1):
            dk = tabel[h].filter(F.col("komoditas") == kom)
            latih = dk.filter((F.col("idx") >= 26) & (F.col("idx") < o - h))
            uji = dk.filter(F.col("idx") == o - 1)
            nl = o - h - 26
            pr = pipeline_ridge(nl).fit(latih).transform(uji).first()["prediction"]
            pg = pipeline_gbt().fit(latih).transform(uji).first()["prediction"]
            b = harga[o - 1]
            hasil.append((kom, o, h, harga[o - 1 + h], b,
                          b * (1 + pr), b * (1 + pg), b * (1 + (pr + pg) / 3)))
    print(f"  selesai {kom} ({time.time() - t0:.0f} dtk)", flush=True)
    return hasil


with ThreadPoolExecutor(max_workers=arg.paralel) as ex:
    semua = [baris for bagian in ex.map(kerjakan, komoditas) for baris in bagian]

df = spark.createDataFrame(semua, "komoditas string, origin int, h int, aktual double, naive double, ridge double, gbt double, gabungan double")
hasil = {}
for horizon in (4, 12):
    sub = df.filter(F.col("h") <= horizon)
    agg = []
    for m in ("naive", "ridge", "gbt", "gabungan"):
        galat = F.col(m) - F.col("aktual")
        agg += [F.round(F.avg(F.abs(galat) / F.col("aktual")) * 100, 1).alias(f"mape_{m}"),
                F.round(F.avg(F.abs(galat))).alias(f"mae_{m}"),
                F.round(F.sqrt(F.avg(galat * galat))).alias(f"rmse_{m}")]
    per = {r["komoditas"]: r.asDict() for r in sub.groupBy("komoditas").agg(*agg).orderBy("komoditas").collect()}
    rata = {m: round(sum(v[f"mape_{m}"] for v in per.values()) / len(per), 1) for m in ("naive", "ridge", "gbt", "gabungan")}
    hasil[f"{horizon}_minggu"] = {"per_komoditas": per, "rata_rata_6_komoditas_mape": rata}
    print(f"\n=== MAPE horizon 1..{horizon} minggu (%), makin kecil makin baik ===")
    print(f"{'komoditas':24s}{'Naive':>8s}{'Ridge':>8s}{'GBT':>8s}{'Gabungan':>10s}")
    for k, v in per.items():
        print(f"{k:24s}{v['mape_naive']:8.1f}{v['mape_ridge']:8.1f}{v['mape_gbt']:8.1f}{v['mape_gabungan']:10.1f}")
    print(f"{'RATA-RATA 6 komoditas':24s}{rata['naive']:8.1f}{rata['ridge']:8.1f}{rata['gbt']:8.1f}{rata['gabungan']:10.1f}")

hasil["catatan"] = {"origin": origin, "jumlah_minggu": n, "langkah": arg.langkah,
                    "lama_detik": round(time.time() - t0), "spark": spark.version,
                    "pembanding_sklearn_pipeline_py": "lihat README; angka sklearn dijalankan terpisah"}
with open(arg.keluar, "w", encoding="utf-8") as f:
    json.dump(hasil, f, ensure_ascii=False, indent=2)
print("\nHasil disimpan ke", arg.keluar, f"| lama {time.time() - t0:.0f} detik")
spark.stop()
