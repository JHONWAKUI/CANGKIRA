"""Pengujian kit Big Data CANGKIRA. Jalankan dari folder kit:  python -m pytest tests -v
Beberapa tes memakai Spark (butuh Java) dan memakan waktu puluhan detik.
"""
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

AKAR = Path(__file__).resolve().parent.parent
DATA = AKAR / "data_bigdata"
sys.path.insert(0, str(AKAR / "spark"))
sys.path.insert(0, str(AKAR / "mongodb"))
sys.path.insert(0, str(AKAR / "streaming"))


@pytest.fixture(scope="module")
def harga():
    return pd.read_csv(DATA / "harga_long.csv")


def test_jumlah_baris_data(harga):
    assert len(harga) == 8400                      # 1.400 hari x 6 komoditas
    assert harga.harga_rp.notna().sum() == 5982    # 997 hari berharga x 6
    assert harga.komoditas.nunique() == 6


def test_satuan_rupiah(harga):
    assert harga.harga_rp.dropna().min() >= 10_000  # sudah dikali 1.000, bukan ribuan


def test_tidak_ada_interpolasi(harga):
    assert harga.harga_rp.isna().sum() == 2418


def test_mapreduce_sama_dengan_pandas(harga):
    jalur = AKAR / "mapreduce" / "contoh_output" / "part-r-00000"
    assert jalur.exists(), "jalankan mapreduce/bangun_dan_jalankan_lokal.sh dulu"
    mr = {}
    for baris in jalur.read_text().splitlines():
        k, v = baris.split("\t")
        mr[k] = float(v)
    d = harga.dropna(subset=["harga_rp"]).copy()
    d["kunci"] = d.komoditas + "|" + d.tanggal.str[:7]
    ref = d.groupby("kunci").harga_rp.mean().round(2)
    assert set(mr) == set(ref.index)
    assert max(abs(mr[k] - ref[k]) for k in mr) < 0.011


def test_wordcount(harga):
    isi = (AKAR / "mapreduce" / "contoh_output_wordcount" / "part-r-00000").read_text().splitlines()
    hit = {l.split("\t")[0]: int(l.split("\t")[1]) for l in isi}
    assert hit == {k: 997 for k in harga.komoditas.unique()}


def test_log_mapreduce_memuat_counter():
    log = (AKAR / "mapreduce" / "contoh_log.txt").read_text()
    assert "completed successfully" in log and "BARIS_VALID=5982" in log


@pytest.fixture(scope="module")
def spark():
    from umum import buat_spark
    s = buat_spark("uji-kit", partisi=2)
    yield s
    s.stop()


def test_reducebykey_sama_dengan_groupby_pandas(spark, harga):
    sc = spark.sparkContext
    rdd = sc.textFile(str(DATA / "harga_long.csv")).filter(lambda b: not b.startswith("tanggal") and b.split(",")[2] != "")
    hasil = dict(rdd.map(lambda b: (b.split(",")[1], (float(b.split(",")[2]), 1)))
                 .reduceByKey(lambda a, b: (a[0] + b[0], a[1] + b[1])).mapValues(lambda v: v[0] / v[1]).collect())
    ref = harga.groupby("komoditas").harga_rp.mean()
    assert all(abs(hasil[k] - ref[k]) < 1e-6 for k in ref.index)


def test_deret_mingguan_spark_sama_dengan_pandas(spark, harga):
    from deret import baca_harga, deret_mingguan
    sp = deret_mingguan(baca_harga(spark, str(DATA / "harga_long.csv"))).toPandas()
    p = pd.read_csv(DATA / "harga_long.csv", parse_dates=["tanggal"]).pivot(index="tanggal", columns="komoditas", values="harga_rp")
    w = p.resample("W").mean().ffill().bfill()
    assert sp.groupby("komoditas").size().eq(len(w)).all()
    for k in w.columns:
        s = sp[sp.komoditas == k].sort_values("idx").harga.values
        assert abs(s - w[k].values).max() < 1e-6


def test_skema_parquet_sql(spark):
    keluar = AKAR / "spark" / "hasil_parquet" / "q2_volatilitas"
    assert keluar.exists(), "jalankan spark/02_sql.py dulu"
    df = spark.read.parquet(str(keluar))
    assert set(df.columns) == {"komoditas", "volatilitas", "n_minggu"} and df.count() == 6


def test_streaming_lokal_sama_dengan_pandas():
    from uji_streaming_lokal import jalankan
    n_batch, hasil, cocok = jalankan(jumlah_berkas=6)
    assert cocok and n_batch >= 2


def test_crud_mongomock():
    from crud_demo import demo
    from koneksi import dapatkan_db
    r = demo(dapatkan_db("uji_crud", tiruan=True))
    assert r["insert_many"] == 3 and r["jumlah_awal"] == 4 and r["update_one"] == 1 and r["update_many"] == 2
    assert r["delete_one"] == 1 and r["delete_many"] == 2 and r["sisa"] == 1


def test_indeks_unik_mongomock():
    import mongomock
    from muat_ke_mongo import siapkan_indeks
    import pymongo.errors as pe
    db = mongomock.MongoClient()["x"]
    siapkan_indeks(db)
    db.prices.insert_one({"commodity_id": "A", "date": "2026-01-01", "price_rp": 1})
    with pytest.raises(pe.DuplicateKeyError):
        db.prices.insert_one({"commodity_id": "A", "date": "2026-01-01", "price_rp": 2})


def test_skema_hasil_mllib():
    jalur = AKAR / "spark" / "hasil_mllib.json"
    assert jalur.exists(), "jalankan spark/03_mllib.py dulu"
    h = json.loads(jalur.read_text())
    for kunci in ("4_minggu", "12_minggu"):
        r = h[kunci]["rata_rata_6_komoditas_mape"]
        assert set(r) == {"naive", "ridge", "gbt", "gabungan"} and all(0 < v < 100 for v in r.values())
        assert len(h[kunci]["per_komoditas"]) == 6
