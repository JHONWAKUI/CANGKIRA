"""Modul model MLlib yang dipakai pipeline_end_to_end.py (ramalan akhir, tanpa backtest).

Logika fitur/model sama dengan 03_mllib.py (yang berfokus pada evaluasi rolling-origin).
"""
import math

from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import GBTRegressor, LinearRegression
from pyspark.sql import Window
from pyspark.sql import functions as F

FITUR = ["l1", "l2", "l3", "l4", "l8", "l12", "m8", "m26", "musim", "sin_w", "cos_w"]


def tabel_fitur(mingguan, h: int):
    """Fitur + target untuk horizon h. mingguan: komoditas, idx, minggu, harga."""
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


def ramal_akhir(tabel_h, kom: str, h: int, n: int):
    """Latih dengan seluruh data (idx 26..n-h-1) dan ramal dari minggu terakhir (idx n-1). Return (ridge, gbt) berupa return relatif."""
    dk = tabel_h.filter(F.col("komoditas") == kom)
    latih = dk.filter((F.col("idx") >= 26) & (F.col("idx") < n - h))
    uji = dk.filter(F.col("idx") == n - 1)
    nl = n - h - 26
    pr = pipeline_ridge(nl).fit(latih).transform(uji).first()["prediction"]
    pg = pipeline_gbt().fit(latih).transform(uji).first()["prediction"]
    return pr, pg
