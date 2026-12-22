"""Praktikum minggu 12: producer Kafka. Memutar ulang data harga (satu pesan per baris) ke topic 'harga'.

Prasyarat: broker Kafka jalan (docker compose --profile kafka up -d) dan  pip install kafka-python
Pakai: python streaming/producer_kafka.py --jeda 0.05 --maks 500
Pesan : JSON {"tanggal","komoditas","harga_rp"}, kunci pesan = komoditas (satu komoditas selalu ke partisi yang sama).
STATUS: belum diuji dengan broker Kafka asli (tidak ada Docker di lingkungan pembuat kit).
"""
import argparse
import json
import time
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data_bigdata" / "harga_long.jsonl"


def baris_harga(maks: int = 0, hanya_berharga: bool = True):
    """Generator baris harga; dipisah agar bisa diuji tanpa Kafka."""
    n = 0
    with open(DATA, encoding="utf-8") as f:
        for baris in f:
            r = json.loads(baris)
            if hanya_berharga and r["harga_rp"] is None:
                continue
            yield r
            n += 1
            if maks and n >= maks:
                return


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="localhost:9092")
    ap.add_argument("--topic", default="harga")
    ap.add_argument("--jeda", type=float, default=0.05, help="detik antar pesan")
    ap.add_argument("--maks", type=int, default=500, help="jumlah pesan (0 = semua)")
    a = ap.parse_args()
    from kafka import KafkaProducer  # diimpor di sini agar modul tetap bisa dipakai tanpa kafka-python

    p = KafkaProducer(bootstrap_servers=a.server, key_serializer=str.encode,
                      value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode())
    kirim = 0
    for r in baris_harga(a.maks):
        p.send(a.topic, key=r["komoditas"], value=r)
        kirim += 1
        if kirim % 100 == 0:
            print(f"terkirim {kirim} pesan", flush=True)
        time.sleep(a.jeda)
    p.flush()
    print(f"Selesai: {kirim} pesan ke topic '{a.topic}'.")
