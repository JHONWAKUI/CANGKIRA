"""Memuat data CANGKIRA ke MongoDB: prices, weather, (opsional) forecasts, model_runs, poc_scores; membuat indeks unik.

Pakai: python mongodb/muat_ke_mongo.py [--tiruan] [--hasil spark/hasil_mllib.json]
Aman dijalankan berulang: memakai upsert pada kunci unik (tidak menggandakan data).
"""
import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from koneksi import dapatkan_db

AKAR = Path(__file__).resolve().parent.parent
DATA = AKAR / "data_bigdata"


def siapkan_indeks(db):
    db.prices.create_index([("commodity_id", 1), ("date", 1)], unique=True)
    db.weather.create_index([("date", 1)], unique=True)
    db.forecasts.create_index([("run_id", 1), ("commodity_id", 1), ("target_date", 1)], unique=True)
    db.model_runs.create_index([("created_at", -1)])
    db.poc_scores.create_index([("run_id", 1), ("month", 1)], unique=True)
    db.users.create_index([("username", 1)], unique=True)


def upsert_banyak(koleksi, dokumen, kunci):
    """Upsert per dokumen berdasarkan kunci unik. bulk_write dipakai bila didukung (MongoDB asli)."""
    from pymongo import ReplaceOne
    ops = [ReplaceOne({k: d[k] for k in kunci}, d, upsert=True) for d in dokumen]
    try:
        koleksi.bulk_write(ops)
    except TypeError:   # mongomock versi lama tidak mengenal argumen bulk pymongo terbaru
        for d in dokumen:
            koleksi.replace_one({k: d[k] for k in kunci}, d, upsert=True)


def muat_harga_cuaca(db) -> tuple:
    harga = []
    with open(DATA / "harga_long.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            harga.append({"commodity_id": r["komoditas"], "date": r["tanggal"],
                          "price_rp": int(r["harga_rp"]) if r["harga_rp"] else None})
    cuaca = []
    with open(DATA / "cuaca_harian.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cuaca.append({"date": r["tanggal"], "season": r["musim"], "temp_c": float(r["suhu_c"]),
                          "humidity_pct": float(r["kelembapan_pct"]), "rain_mm": float(r["hujan_mm"])})
    upsert_banyak(db.prices, harga, ("commodity_id", "date"))
    upsert_banyak(db.weather, cuaca, ("date",))
    return len(harga), len(cuaca)


def muat_hasil_model(db, jalur_json: Path) -> int:
    """Simpan ringkasan hasil MLlib sebagai satu dokumen model_runs."""
    if not jalur_json.exists():
        return 0
    h = json.loads(jalur_json.read_text(encoding="utf-8"))
    run_id = "mllib-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    db.model_runs.insert_one({"run_id": run_id, "created_at": dt.datetime.now(), "engine": "spark-mllib",
                              "metrik": {k: h[k] for k in h if k.endswith("_minggu")}, "catatan": h.get("catatan")})
    return 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiruan", action="store_true")
    ap.add_argument("--hasil", default=str(AKAR / "spark" / "hasil_mllib.json"))
    a = ap.parse_args()
    db = dapatkan_db("cangkira", a.tiruan)
    siapkan_indeks(db)
    nh, nc = muat_harga_cuaca(db)
    print(f"prices: {nh} dokumen | weather: {nc} dokumen | model_runs ditambah: {muat_hasil_model(db, Path(a.hasil))}")
    print("Hitung di database -> prices:", db.prices.count_documents({}), "weather:", db.weather.count_documents({}))
