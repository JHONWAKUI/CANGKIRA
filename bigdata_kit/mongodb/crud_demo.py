"""Praktikum minggu 10: operasi CRUD MongoDB dengan driver Python (setara crud_demo.mongosh.js).

Pakai: python mongodb/crud_demo.py            (MongoDB lokal / MONGODB_URI)
       python mongodb/crud_demo.py --tiruan   (mongomock: hanya menguji logika, tanpa server)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from koneksi import dapatkan_db


def demo(db) -> dict:
    """Menjalankan CRUD lengkap dan mengembalikan ringkasan hasil (dipakai juga oleh pytest)."""
    h = db["harga"]
    h.drop()
    ring = {}
    # CREATE
    h.insert_one({"commodity_id": "Cabai_Rawit_Merah", "date": "2026-10-30", "price_rp": 63750})
    r = h.insert_many([
        {"commodity_id": "Cabai_Rawit_Merah", "date": "2026-10-29", "price_rp": 64000},
        {"commodity_id": "Bawang_Merah", "date": "2026-10-30", "price_rp": 37500},
        {"commodity_id": "Bawang_Merah", "date": "2026-10-29", "price_rp": 37500}])
    ring["insert_many"] = len(r.inserted_ids)
    # READ: filter + projection + sort
    ring["find_filter"] = list(h.find({"commodity_id": "Cabai_Rawit_Merah", "price_rp": {"$gt": 63000}},
                                      {"_id": 0, "date": 1, "price_rp": 1}).sort("date", -1))
    ring["jumlah_awal"] = h.count_documents({})
    # UPDATE
    ring["update_one"] = h.update_one({"commodity_id": "Bawang_Merah", "date": "2026-10-30"},
                                      {"$set": {"price_rp": 38000, "dikoreksi": True}}).modified_count
    ring["update_many"] = h.update_many({"commodity_id": "Bawang_Merah"}, {"$set": {"satuan": "Rp/kg"}}).modified_count
    ring["agregasi"] = {d["_id"]: round(d["rata2"], 1) for d in h.aggregate(
        [{"$group": {"_id": "$commodity_id", "rata2": {"$avg": "$price_rp"}}}])}
    # DELETE
    ring["delete_one"] = h.delete_one({"commodity_id": "Cabai_Rawit_Merah", "date": "2026-10-29"}).deleted_count
    ring["delete_many"] = h.delete_many({"commodity_id": "Bawang_Merah"}).deleted_count
    ring["sisa"] = h.count_documents({})
    h.drop()
    return ring


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiruan", action="store_true")
    a = ap.parse_args()
    for k, v in demo(dapatkan_db("cangkira_latihan", a.tiruan)).items():
        print(f"{k:14s}: {v}")
