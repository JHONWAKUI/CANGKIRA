"""Koneksi MongoDB. Jika MONGODB_URI diisi -> MongoDB sungguhan (pymongo). Jika tidak dan --tiruan -> mongomock (uji logika)."""
import os


def dapatkan_db(nama: str = "cangkira", tiruan: bool = False):
    uri = os.getenv("MONGODB_URI")
    if uri and not tiruan:
        from pymongo import MongoClient
        return MongoClient(uri, serverSelectionTimeoutMS=5000)[nama]
    if tiruan:
        import mongomock
        return mongomock.MongoClient()[nama]
    from pymongo import MongoClient   # bawaan: mongod lokal
    return MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=5000)[nama]
