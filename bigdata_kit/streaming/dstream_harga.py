"""Praktikum minggu 11: Spark Streaming klasik (DStream, micro-batching) - versi lokal tanpa Kafka.

DStream dibuat dari antrean RDD (queueStream): tiap RDD = satu micro-batch. Operasi: map, reduceByKey,
updateStateByKey (status berjalan). Catatan: integrasi Kafka untuk DStream versi Python sudah dihapus sejak
Spark 3.0; untuk Kafka pakai Structured Streaming (spark_streaming_kafka.py). DStream sendiri sudah usang (deprecated).

Pakai: python streaming/dstream_harga.py   -> mencetak hasil tiap batch dan menyimpan streaming/contoh_output_dstream.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pyspark import SparkConf, SparkContext
from pyspark.streaming import StreamingContext

from producer_kafka import baris_harga


def jalankan(jumlah_batch: int = 5, ukuran: int = 300):
    sc = SparkContext(conf=SparkConf().setMaster("local[2]").setAppName("cangkira-dstream"))
    sc.setLogLevel("ERROR")
    ssc = StreamingContext(sc, 1)
    ssc.checkpoint(str(Path(__file__).resolve().parent / "_ckpt_dstream"))
    semua = list(baris_harga(jumlah_batch * ukuran))
    antrean = [sc.parallelize(semua[i * ukuran:(i + 1) * ukuran]) for i in range(jumlah_batch)]
    aliran = ssc.queueStream(antrean, oneAtATime=True)
    pasangan = aliran.map(lambda r: (r["komoditas"], (r["harga_rp"], 1)))
    per_batch = pasangan.reduceByKey(lambda a, b: (a[0] + b[0], a[1] + b[1]))
    berjalan = pasangan.updateStateByKey(
        lambda baru, lama: (lambda l, bs: (l[0] + sum(b[0] for b in bs), l[1] + sum(b[1] for b in bs)))(lama or (0.0, 0), baru))
    hasil = []
    per_batch.foreachRDD(lambda t, rdd: print("batch:", sorted((k, v[1]) for k, v in rdd.collect())))
    berjalan.foreachRDD(lambda t, rdd: hasil.append({k: round(v[0] / v[1], 2) for k, v in rdd.collect()}))
    ssc.start()
    ssc.awaitTerminationOrTimeout(jumlah_batch + 4)
    ssc.stop(True, True)
    return [h for h in hasil if h]


if __name__ == "__main__":
    h = jalankan()
    print("Rata-rata berjalan (akhir):", h[-1] if h else None)
    Path(__file__).with_name("contoh_output_dstream.json").write_text(json.dumps(h[-1] if h else {}, indent=2))
