"""Praktikum minggu 12 dan 15: Spark Structured Streaming membaca topic Kafka 'harga'.

Pakai (paket Kafka diunduh otomatis oleh Spark saat pertama kali jalan, perlu internet):
  spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.3 streaming/spark_streaming_kafka.py
STATUS: belum diuji dengan broker Kafka asli. Logika agregasinya (agregasi_stream.py) diuji lewat uji_streaming_lokal.py.
"""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from agregasi_stream import SKEMA, agregasi

ap = argparse.ArgumentParser()
ap.add_argument("--server", default="localhost:9092")
ap.add_argument("--topic", default="harga")
ap.add_argument("--detik", type=int, default=5, help="interval micro-batch")
a = ap.parse_args()

spark = SparkSession.builder.appName("cangkira-stream-kafka").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
mentah = (spark.readStream.format("kafka").option("kafka.bootstrap.servers", a.server)
          .option("subscribe", a.topic).option("startingOffsets", "earliest").load())
json_df = mentah.select(F.from_json(F.col("value").cast("string"), SKEMA).alias("j")).select("j.*")
q = (agregasi(json_df).writeStream.outputMode("complete").format("console")
     .trigger(processingTime=f"{a.detik} seconds").start())
q.awaitTermination()
