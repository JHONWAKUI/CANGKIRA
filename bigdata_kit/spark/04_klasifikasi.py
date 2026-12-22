"""Minggu 13-14: klasifikasi "apakah harga minggu depan naik?" dengan Pipeline MLlib.
Tokenizer, HashingTF, StringIndexer, OneHotEncoder, VectorAssembler, LogisticRegression, BinaryClassificationEvaluator."""
from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.feature import HashingTF, OneHotEncoder, StringIndexer, Tokenizer, VectorAssembler
from pyspark.sql import Window, functions as F

from umum import DATA, buat_spark

s = buat_spark("klasifikasi")
d = s.read.csv(str(DATA / "harga_long.csv"), header=True, inferSchema=True)
kom, tgl, harga = "komoditas", "tanggal", "harga_rp"
m = (d.where(F.col(harga).isNotNull()).groupBy(F.col(kom).alias("komoditas"), F.date_trunc("week", tgl).alias("minggu"))
     .agg(F.avg(harga).alias("harga")))
w = Window.partitionBy("komoditas").orderBy("minggu")
m = (m.withColumn("lalu", F.lag("harga").over(w)).withColumn("depan", F.lead("harga").over(w)).dropna()
     .withColumn("perubahan", F.col("harga") / F.col("lalu") - 1)
     .withColumn("label", (F.col("depan") > F.col("harga")).cast("double"))
     .withColumn("teks", F.regexp_replace("komoditas", "_", " ")))
m = m.withColumn("t", F.col("minggu").cast("long"))
batas = m.approxQuantile("t", [0.8], 0)[0]  # latih 80% awal, uji 20% akhir (tanpa acak)
latih, uji = m.where(F.col("t") <= batas).cache(), m.where(F.col("t") > batas).cache()
p = Pipeline(stages=[
    StringIndexer(inputCol="komoditas", outputCol="idx", handleInvalid="keep"),
    OneHotEncoder(inputCols=["idx"], outputCols=["oh"]),
    Tokenizer(inputCol="teks", outputCol="kata"),
    HashingTF(inputCol="kata", outputCol="tf", numFeatures=32),
    VectorAssembler(inputCols=["oh", "tf", "perubahan"], outputCol="fitur"),
    LogisticRegression(featuresCol="fitur", labelCol="label", regParam=0.05),
]).fit(latih)
h = p.transform(uji)
auc = BinaryClassificationEvaluator(labelCol="label").evaluate(h)
akurasi = h.where(F.col("prediction") == F.col("label")).count() / h.count()
naik = h.agg(F.avg("label")).first()[0]
print(f"Data latih {latih.count()}, data uji {uji.count()}")
print(f"AUC = {auc:.3f} (0,5 = setara menebak)")
print(f"Akurasi = {akurasi:.3f}; pembanding tebak mayoritas = {max(naik, 1 - naik):.3f}")
h.select("komoditas", "minggu", "label", "prediction").show(8, truncate=False)
s.stop()
