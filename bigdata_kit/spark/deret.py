"""Membangun deret harga MINGGUAN di Spark (setara pipeline.py CANGKIRA).

Langkah: rata-rata harga per minggu (minggu berakhir Minggu, seperti pandas resample('W')),
isi minggu tanpa harga dengan nilai sebelumnya (ffill) lalu nilai sesudahnya (bfill).
Keluaran DataFrame: komoditas, idx (0..n-1), minggu (tanggal Minggu), harga.
"""
from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F


def baca_harga(spark: SparkSession, jalur: str) -> DataFrame:
    return (spark.read.option("header", True).csv(jalur)
            .select(F.to_date("tanggal").alias("tanggal"), "komoditas",
                    F.col("harga_rp").cast("double").alias("harga_rp")))


def deret_mingguan(harga: DataFrame) -> DataFrame:
    spark = harga.sparkSession
    h = harga.withColumn("minggu", F.date_add(F.date_trunc("week", "tanggal").cast("date"), 6))
    rentang = h.agg(F.min("minggu").alias("a"), F.max("minggu").alias("b")).first()
    kal = spark.sql(f"SELECT explode(sequence(to_date('{rentang.a}'), to_date('{rentang.b}'), interval 7 days)) AS minggu")
    kom = h.select("komoditas").distinct()
    grid = kom.crossJoin(kal)
    rata = h.groupBy("komoditas", "minggu").agg(F.avg("harga_rp").alias("harga"))   # avg mengabaikan null
    g = grid.join(rata, ["komoditas", "minggu"], "left")
    w_maju = Window.partitionBy("komoditas").orderBy("minggu").rowsBetween(Window.unboundedPreceding, 0)
    w_mundur = Window.partitionBy("komoditas").orderBy("minggu").rowsBetween(0, Window.unboundedFollowing)
    g = g.withColumn("harga", F.last("harga", ignorenulls=True).over(w_maju))        # ffill
    g = g.withColumn("harga", F.first("harga", ignorenulls=True).over(w_mundur))     # bfill
    w_idx = Window.partitionBy("komoditas").orderBy("minggu")
    return g.withColumn("idx", F.row_number().over(w_idx) - 1).select("komoditas", "idx", "minggu", "harga")
