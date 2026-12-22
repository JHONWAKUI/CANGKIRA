"""Uji logika Structured Streaming TANPA Kafka (minggu 11-12).

Data harga dipecah menjadi beberapa berkas JSON yang "tiba" satu per satu di folder; Spark membacanya sebagai aliran
(maxFilesPerTrigger=1 -> satu micro-batch per berkas) dengan fungsi agregasi yang sama seperti versi Kafka.
Hasil akhir dibandingkan dengan perhitungan pandas.

Pakai: python streaming/uji_streaming_lokal.py
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "spark"))
from agregasi_stream import SKEMA, agregasi
from producer_kafka import baris_harga
from umum import buat_spark


def jalankan(jumlah_berkas: int = 8):
    baris = list(baris_harga())
    tmp = Path(tempfile.mkdtemp(prefix="stream_"))
    for i in range(jumlah_berkas):
        with open(tmp / f"batch_{i:02d}.json", "w", encoding="utf-8") as f:
            for r in baris[i::jumlah_berkas]:
                f.write(json.dumps(r) + "\n")
    spark = buat_spark("cangkira-stream-uji", partisi=2)
    aliran = spark.readStream.schema(SKEMA).option("maxFilesPerTrigger", 1).json(str(tmp))
    q = (agregasi(aliran).writeStream.outputMode("complete").format("memory").queryName("agregat")
         .trigger(availableNow=True).start())
    q.awaitTermination()
    n_batch = len(q.recentProgress)
    hasil = {r["komoditas"]: r.asDict() for r in spark.sql("SELECT * FROM agregat").collect()}
    spark.stop()
    shutil.rmtree(tmp, ignore_errors=True)
    # pembanding pandas
    pdf = pd.DataFrame(baris)
    ref = pdf.groupby("komoditas").agg(pesan=("harga_rp", "size"), rata2=("harga_rp", "mean"))
    cocok = all(hasil[k]["pesan"] == ref.loc[k, "pesan"] and abs(hasil[k]["rata2"] - ref.loc[k, "rata2"]) < 0.01 for k in ref.index)
    return n_batch, hasil, cocok


if __name__ == "__main__":
    n_batch, hasil, cocok = jalankan()
    print(f"Micro-batch diproses: {n_batch}")
    for k, v in sorted(hasil.items()):
        print(f"  {k:22s} pesan={v['pesan']:4d} rata2=Rp{v['rata2']:,.2f} tanggal_terakhir={v['tanggal_terakhir']}")
    print("Hasil streaming == pandas:", cocok)
    sys.exit(0 if cocok else 1)
