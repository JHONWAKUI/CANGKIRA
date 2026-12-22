"""Pengujian otomatis CANGKIRA: unit (ingest, POC, model) dan blackbox API untuk kebutuhan F1-F6."""
import io
import time

import pandas as pd
import pytest
from fastapi.testclient import TestClient

import forecast
import ingest
import main


@pytest.fixture(scope="module")
def klien():
    with TestClient(main.app) as c:
        yield c


def contoh(n=5, tgl=None):
    tgl = tgl or pd.date_range("2024-01-01", periods=n)
    return pd.DataFrame({"Tanggal": tgl, "Musim": "Hujan", "Harga_Cabai_Merah_Besar": [41.25, "-", 40.0, 42.5, 43.0][:n]})


# --- F2: impor dan validasi ---
def test_tanggal_ganda_ditolak():
    d = contoh()
    d.loc[1, "Tanggal"] = d.loc[0, "Tanggal"]
    with pytest.raises(ingest.ImporError, match="ganda"):
        ingest.validasi(d)


def test_kolom_wajib():
    with pytest.raises(ingest.ImporError, match="Kolom wajib"):
        ingest.validasi(pd.DataFrame({"x": [1]}))


def test_harga_negatif_ditolak():
    d = contoh()
    d.loc[0, "Harga_Cabai_Merah_Besar"] = -5
    with pytest.raises(ingest.ImporError, match="negatif"):
        ingest.validasi(d)


def test_strip_menjadi_kosong_dan_dikali_1000():
    h, _, lap = ingest.validasi(contoh())
    assert len(h) == 4 and lap["harga_kosong"] == 1 and lap["dikali_1000"]
    assert h.price_rp.iloc[0] == 41250


def test_kelembapan_di_luar_rentang_ditolak():
    d = contoh()
    d["Kelembapan_Relatif_Persen"] = 120
    with pytest.raises(ingest.ImporError, match="Kelembapan"):
        ingest.validasi(d)


# --- data awal dan F3/F5 ---
def test_data_awal_termuat(klien):
    st = klien.get("/api/status").json()
    assert st["dari"] == "2023-01-02" and st["sampai"] == "2026-10-30"
    assert len(klien.get("/api/commodities").json()) == 6


def test_ringkasan_dan_filter(klien):
    semua = klien.get("/api/summary").json()
    assert len(semua) == 6
    hujan = klien.get("/api/summary?musim=Hujan").json()
    assert hujan[0]["avg"] != semua[0]["avg"] or len(hujan) == 6


def test_skor_poc_desember(klien):
    p = klien.get("/api/poc").json()
    assert len(p) == 12
    assert max(p, key=lambda x: x["score"])["month"] == 12
    assert [x["score"] for x in p if x["month"] == 12][0] == 0.859


def test_wilayah(klien):
    w = klien.get("/api/region").json()
    assert w["profil"] and w["panen"] and len(w["hujan_bulanan"]) == 12


# --- F1: peran ---
def test_pengurus_ditolak_impor(klien):
    main.app.dependency_overrides[main.pengguna] = lambda: {"id": "x", "email": "p@x", "role": "pengurus"}
    try:
        r = klien.post("/api/import", files={"file": ("a.csv", b"Tanggal\n2024-01-01", "text/csv")})
        assert r.status_code == 403
        assert klien.get("/api/summary").status_code == 200
    finally:
        main.app.dependency_overrides.clear()


def test_impor_berkas_ganda_ditolak_api(klien):
    csv = "Tanggal,Harga_Cabai_Merah_Besar\n2024-01-01,40\n2024-01-01,41\n".encode()
    r = klien.post("/api/import", files={"file": ("dup.csv", csv, "text/csv")})
    assert r.status_code == 400 and "ganda" in r.json()["detail"]


def test_impor_ulang_tidak_menggandakan(klien):
    n0 = klien.get("/api/status").json()["n"]
    csv = "Tanggal,Harga_Cabai_Merah_Besar\n2026-10-30,57.5\n".encode()
    assert klien.post("/api/import", files={"file": ("ulang.csv", csv, "text/csv")}).status_code == 200
    assert klien.get("/api/status").json()["n"] == n0
    assert klien.get("/api/imports").json()[0]["filename"] == "ulang.csv"


# --- F4/F6: prakiraan dan PDF ---
def test_prakiraan_pdf(klien, monkeypatch):
    asli = forecast.jalankan
    monkeypatch.setattr(forecast, "jalankan", lambda t, h, m, hz: asli(t, h, m, hz, langkah=26))
    jid = klien.post("/api/forecast/start", json={"commodity_ids": ["bawang_putih"], "model": "gabungan", "horizon": 4}).json()["job"]
    for _ in range(120):
        j = klien.get(f"/api/forecast/job/{jid}").json()
        if j["status"] != "berjalan":
            break
        time.sleep(1)
    assert j["status"] == "selesai", j
    run = klien.get(f"/api/runs/{j['run_ids'][0]}").json()
    assert len(run["results"]) == 4
    assert all(x["low"] <= x["yhat"] <= x["high"] for x in run["results"])
    assert "naive" in run["evaluation"]["metrik"]["4"]
    pdf = klien.get(f"/api/report/{run['id']}")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    assert klien.get("/api/evaluation").json()[0]["commodity"] == "Bawang Putih"


def test_horizon_tidak_sah(klien):
    assert klien.post("/api/forecast/start", json={"horizon": 7}).status_code == 400
    assert klien.post("/api/forecast/start", json={"model": "xx"}).status_code == 400


# --- F1/N3: login dan peran (Supabase Auth ditiru) ---
def test_login_dan_peran(klien, monkeypatch):
    import auth, db

    class Palsu:
        def __init__(self, ok): self.status_code, self._j = (200 if ok else 401), {"id": "u-1", "email": "a@b.id"}
        def json(self): return self._j

    monkeypatch.setattr(auth, "WAJIB_LOGIN", True)
    monkeypatch.setattr(auth, "LOKAL", False)
    monkeypatch.setattr(auth.httpx, "get", lambda *a, **k: Palsu(k["headers"]["Authorization"] == "Bearer sah"))
    auth._cache.clear()
    assert klien.get("/api/summary").status_code == 401                                      # tanpa token ditolak
    assert klien.get("/api/summary", headers={"Authorization": "Bearer palsu"}).status_code == 401
    h = {"Authorization": "Bearer sah"}
    assert klien.get("/api/me", headers=h).json()["role"] == "pengurus"                      # bawaan: pengurus
    assert klien.post("/api/import", headers=h, files={"file": ("a.csv", b"x", "text/csv")}).status_code == 403
    db.run("INSERT INTO profiles (user_id, email, role) VALUES ('u-1', 'a@b.id', 'admin')")
    auth._cache.clear()
    assert klien.get("/api/me", headers=h).json()["role"] == "admin"
    db.run("DELETE FROM profiles")
    auth._cache.clear()


def test_master_data_ubah_komoditas(klien):
    r = klien.put("/api/commodities/bawang_putih", json={"name": "Bawang Putih Kating", "group_name": "Bawang"})
    assert r.status_code == 200
    assert any(k["name"] == "Bawang Putih Kating" for k in klien.get("/api/commodities").json())
    assert klien.put("/api/commodities/bawang_putih", json={"name": "", "group_name": "Bawang"}).status_code == 400
    assert klien.put("/api/commodities/tidak_ada", json={"name": "X", "group_name": "Cabai"}).status_code == 404
    klien.put("/api/commodities/bawang_putih", json={"name": "Bawang Putih", "group_name": "Bawang"})
