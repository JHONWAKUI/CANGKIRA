"""Praktikum minggu 7: Spark SQL dan DataFrame.

Q1  Pola musim: rata-rata harga musim hujan vs kemarau per komoditas (join dengan cuaca).
Q2  Volatilitas: simpangan baku log-return mingguan per komoditas.
Q3  Rata-rata harga per bulan dalam setahun (indeks musiman sederhana).
Q4  Hubungan curah hujan bulanan dengan harga (korelasi) - hanya deskriptif, bukan prediktor.
Hasil ditulis sebagai Parquet ke spark/hasil_parquet/.

Pakai: python spark/02_sql.py
"""
from pyspark.sql import Window
from pyspark.sql import functions as F

from deret import baca_harga, deret_mingguan
from umum import AKAR, DATA, buat_spark

spark = buat_spark("cangkira-sql")
KELUAR = AKAR / "spark" / "hasil_parquet"

harga = baca_harga(spark, str(DATA / "harga_long.csv"))
cuaca = (spark.read.option("header", True).option("inferSchema", True).csv(str(DATA / "cuaca_harian.csv"))
         .withColumn("tanggal", F.to_date("tanggal")))
harga.printSchema()
harga.createOrReplaceTempView("harga")
cuaca.createOrReplaceTempView("cuaca")

print("\n--- DataFrame API: select/filter/groupBy/agg ---")
(harga.filter(F.col("harga_rp").isNotNull())
 .groupBy("komoditas").agg(F.count("*").alias("hari"), F.round(F.avg("harga_rp")).alias("rata2"),
                           F.min("harga_rp").alias("min"), F.max("harga_rp").alias("maks"))
 .orderBy("komoditas").show(truncate=False))

print("--- Q1 (SQL murni + join cuaca): rata-rata harga hujan vs kemarau ---")
q1 = spark.sql("""
    SELECT h.komoditas, c.musim, COUNT(h.harga_rp) AS hari, ROUND(AVG(h.harga_rp)) AS rata2
    FROM harga h JOIN cuaca c ON h.tanggal = c.tanggal
    WHERE h.harga_rp IS NOT NULL
    GROUP BY h.komoditas, c.musim ORDER BY h.komoditas, c.musim""")
q1.show(20, truncate=False)

print("--- Q2: volatilitas (simpangan baku log-return mingguan) ---")
mingguan = deret_mingguan(harga)
mingguan.createOrReplaceTempView("mingguan")
w = Window.partitionBy("komoditas").orderBy("minggu")
ret = mingguan.withColumn("ret", F.log(F.col("harga") / F.lag("harga").over(w)))
q2 = (ret.groupBy("komoditas").agg(F.round(F.stddev_samp("ret"), 3).alias("volatilitas"),
                                   F.count("ret").alias("n_minggu")).orderBy("komoditas"))
q2.show(truncate=False)

print("--- Q3: rata-rata harga per bulan kalender (semua tahun) ---")
q3 = spark.sql("""
    SELECT komoditas, MONTH(tanggal) AS bulan, ROUND(AVG(harga_rp)) AS rata2
    FROM harga WHERE harga_rp IS NOT NULL GROUP BY komoditas, MONTH(tanggal)""")
q3.groupBy("komoditas").pivot("bulan", list(range(1, 13))).agg(F.first("rata2")).orderBy("komoditas").show(truncate=False)

print("--- Q4: korelasi curah hujan bulanan vs harga rata-rata bulanan ---")
q4 = spark.sql("""
    WITH hb AS (SELECT komoditas, DATE_TRUNC('month', tanggal) AS bln, AVG(harga_rp) AS harga
                FROM harga WHERE harga_rp IS NOT NULL GROUP BY komoditas, DATE_TRUNC('month', tanggal)),
         cb AS (SELECT DATE_TRUNC('month', tanggal) AS bln, SUM(hujan_mm) AS hujan FROM cuaca GROUP BY DATE_TRUNC('month', tanggal))
    SELECT hb.komoditas, ROUND(CORR(hb.harga, cb.hujan), 3) AS korelasi_hujan, COUNT(*) AS n_bulan
    FROM hb JOIN cb ON hb.bln = cb.bln GROUP BY hb.komoditas ORDER BY hb.komoditas""")
q4.show(truncate=False)

for nama, df in [("q1_musim", q1), ("q2_volatilitas", q2), ("q3_bulanan", q3), ("q4_korelasi_hujan", q4),
                 ("mingguan", mingguan)]:
    df.write.mode("overwrite").parquet(str(KELUAR / nama))
print("Parquet tersimpan di", KELUAR, "->", sorted(p.name for p in KELUAR.iterdir()))
back = spark.read.parquet(str(KELUAR / "q2_volatilitas"))
print("Verifikasi baca ulang Parquet q2:", back.count(), "baris")
spark.stop()
