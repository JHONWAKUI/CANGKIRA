"""CANGKIRA Engine: API FastAPI untuk impor, analisis, prakiraan, kalender POC, dan laporan PDF.
Arsitektur berlapis: main.py (API) -> modul layanan (ingest, forecast, poc, laporan) -> db.py (Repository)."""
import io
import json
import os
import threading
import uuid
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

import analisis
import auth
import bigdata
import db
import forecast
import ingest
import laporan
import poc
from auth import admin, pengguna

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="CANGKIRA Engine", version="2.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
                   allow_methods=["*"], allow_headers=["*"])


@app.middleware("http")
async def header_aman(request, call_next):
    r = await call_next(request)
    r.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer"})
    return r


# ---------- penyimpanan data (Repository) ----------
def simpan_impor(harga: pd.DataFrame, cuaca: pd.DataFrame, lap: dict, filename: str, oleh: str):
    kom = harga[["commodity_id", "name"]].drop_duplicates()
    db.run("INSERT INTO commodities (id, name, group_name) VALUES (:id, :name, :g) "
           "ON CONFLICT (id) DO UPDATE SET name = excluded.name",
           [{"id": r.commodity_id, "name": r["name"], "g": ingest.grup(r["name"])} for _, r in kom.iterrows()])
    db.run("INSERT INTO prices (commodity_id, date, price_rp) VALUES (:c, :d, :p) "
           "ON CONFLICT (commodity_id, date) DO UPDATE SET price_rp = excluded.price_rp",
           [{"c": r.commodity_id, "d": r.date, "p": int(r.price_rp)} for r in harga.itertuples()])
    cw = cuaca.where(pd.notna(cuaca), None)
    db.run("INSERT INTO weather_daily (date, season, temp_c, humidity_pct, soil_moisture, rain_mm) "
           "VALUES (:date, :season, :temp_c, :humidity_pct, :soil_moisture, :rain_mm) "
           "ON CONFLICT (date) DO UPDATE SET season = COALESCE(excluded.season, weather_daily.season), temp_c = COALESCE(excluded.temp_c, weather_daily.temp_c), humidity_pct = COALESCE(excluded.humidity_pct, weather_daily.humidity_pct), "
           "soil_moisture = COALESCE(excluded.soil_moisture, weather_daily.soil_moisture), rain_mm = COALESCE(excluded.rain_mm, weather_daily.rain_mm)",
           cw.to_dict("records"))
    db.run("INSERT INTO import_history (filename, total_rows, price_rows, missing_price, date_from, date_to, note, imported_by) "
           "VALUES (:f, :t, :p, :m, :a, :b, :n, :u)",
           [{"f": filename, "t": lap["baris"], "p": lap["baris_harga"], "m": lap["harga_kosong"], "a": lap["dari"],
             "b": lap["sampai"], "n": "harga dikali 1.000 (berkas dalam ribuan rupiah)" if lap["dikali_1000"] else "", "u": oleh}])
    hitung_poc()


def df_harga() -> pd.DataFrame:
    r = db.q("SELECT CAST(p.date AS TEXT) AS date, c.name, p.price_rp FROM prices p JOIN commodities c ON c.id = p.commodity_id")
    if not r:
        return pd.DataFrame()
    d = pd.DataFrame(r)
    d["date"] = pd.to_datetime(d["date"])
    return d.pivot(index="date", columns="name", values="price_rp").sort_index()


def df_cuaca() -> pd.DataFrame:
    r = db.q("SELECT CAST(date AS TEXT) AS date, season, temp_c, humidity_pct, soil_moisture, rain_mm FROM weather_daily ORDER BY date")
    d = pd.DataFrame(r)
    if len(d):
        d["date"] = pd.to_datetime(d["date"])
        d = d.set_index("date")
    return d


def hitung_poc():
    h, c = df_harga(), df_cuaca()
    if h.empty or c.empty or len(h) < 365:
        return
    hasil = poc.skor_poc(h, c["season"])
    db.run("DELETE FROM poc_scores")
    db.run("INSERT INTO poc_scores (month, score, price_rank, spike_rank, rain_rank, reason) VALUES (:month,:score,:price_rank,:spike_rank,:rain_rank,:reason)", hasil)


def muat_seed():
    """Isi data awal dari berkas seed bila belum pernah ada impor yang selesai (lokal dan Supabase)."""
    if db.q("SELECT 1 AS x FROM import_history LIMIT 1"):
        return
    f = ROOT / "seed" / "harga.xlsx"
    if f.exists():
        h, c, lap = ingest.validasi(pd.read_excel(f))
        simpan_impor(h, c, lap, "harga.xlsx (data awal)", "sistem")
    w = ROOT / "seed" / "wilayah.xlsx"
    if w.exists() and not db.q("SELECT 1 AS x FROM region_data LIMIT 1"):
        s = pd.read_excel(w, sheet_name=None)
        cols = {"Region_Data": ("region_data", ["data_type", "region", "value", "unit", "note", "source_id", "data_status"]),
                "Harvest_Data": ("harvest_data", ["commodity", "metric", "unit", "year", "value", "source_id", "data_status"]),
                "Weather_Data": ("weather_monthly", ["date", "year", "month", "rainy_days", "rainfall_mm", "source_id"])}
        for sheet, (tbl, kol) in cols.items():
            if sheet in s:
                t = s[sheet][kol].astype(object).where(s[sheet][kol].notna(), None)
                t = t.map(lambda v: v.item() if hasattr(v, "item") else v)
                if "date" in kol:
                    t["date"] = pd.to_datetime(t["date"]).dt.strftime("%Y-%m-%d")
                db.run(f"INSERT INTO {tbl} ({','.join(kol)}) VALUES ({','.join(':' + k for k in kol)})", t.to_dict("records"))


@app.on_event("startup")
def mulai():
    db.init_db()
    muat_seed()


# ---------- umum ----------
@app.get("/api/health")
def health():
    return {"status": "ok", "mode": "supabase" if db.ONLINE else "lokal", "login": auth.WAJIB_LOGIN}


@app.post("/api/login")
def login(body: dict):
    return {"token": auth.masuk_lokal(str(body.get("email", "")), str(body.get("password", "")))}


@app.post("/api/logout")
def logout(authorization: str = Header("")):
    auth.keluar_lokal(authorization)
    return {"ok": True}


def _bigdata_boleh():
    return auth.LOKAL or os.getenv("BIGDATA_ONLINE") == "1"


def _bigdata_lokal(tid=None):
    if not _bigdata_boleh():
        raise HTTPException(403, "Menjalankan Big Data dimatikan di server ini.")
    if tid is not None and tid not in bigdata.TUGAS:
        raise HTTPException(404, "Tugas tidak dikenal.")


@app.get("/api/bigdata")
def daftar_bigdata(u=Depends(pengguna)):
    pesan = bigdata.alasan() if _bigdata_boleh() else "Menjalankan Big Data dimatikan. Atur BIGDATA_ONLINE=1 di server."
    return {"pesan": pesan, "hasil": bigdata.hasil(), "tugas": [
        {"id": k, "nama": v[0], "ket": v[1], "kurang": bigdata.kurang(k), **bigdata.status.get(k, {})} for k, v in bigdata.TUGAS.items()]}


@app.post("/api/bigdata/{tid}")
def jalankan_bigdata(tid: str, u=Depends(admin)):
    _bigdata_lokal(tid)
    pesan = bigdata.mulai(tid)
    if pesan:
        raise HTTPException(409, pesan)
    return {"ok": True}


@app.get("/api/bigdata/{tid}/log")
def log_bigdata(tid: str, u=Depends(admin)):
    _bigdata_lokal(tid)
    return {"log": bigdata.log(tid)}


@app.get("/api/me")
def me(u=Depends(pengguna)):
    return u


@app.get("/api/status")
def status(u=Depends(pengguna)):
    r = db.q("SELECT CAST(MAX(date) AS TEXT) AS sampai, CAST(MIN(date) AS TEXT) AS dari, COUNT(*) AS n FROM prices")[0]
    umur = (date.today() - date.fromisoformat(r["sampai"])).days if r["sampai"] else None
    return {**r, "umur_hari": umur, "usang": umur is not None and umur > 14}


@app.get("/api/commodities")
def commodities(u=Depends(pengguna)):
    return db.q("SELECT id, name, group_name FROM commodities ORDER BY group_name, name")


@app.put("/api/commodities/{cid}")
def ubah_komoditas(cid: str, body: dict, u=Depends(admin)):
    """Master data: ubah nama tampilan dan kelompok komoditas."""
    nama, grp = str(body.get("name", "")).strip(), str(body.get("group_name", "")).strip()
    if not nama or grp not in ("Cabai", "Bawang"):
        raise HTTPException(400, "Nama wajib diisi dan kelompok harus Cabai atau Bawang.")
    if not db.run("UPDATE commodities SET name = :n, group_name = :g WHERE id = :i", n=nama, g=grp, i=cid):
        raise HTTPException(404, "Komoditas tidak ditemukan.")
    return {"pesan": "Tersimpan."}


# ---------- impor ----------
@app.post("/api/import")
async def impor(file: UploadFile = File(...), u=Depends(admin)):
    isi = await file.read()
    if len(isi) > 5_000_000:
        raise HTTPException(400, "Berkas lebih dari 5 MB.")
    try:
        d = ingest.baca_berkas(io.BytesIO(isi), file.filename or "")
        h, c, lap = ingest.validasi(d)
    except ingest.ImporError as e:
        raise HTTPException(400, str(e))
    except Exception as e:  # berkas rusak
        raise HTTPException(400, f"Berkas tidak bisa dibaca: {e}")
    simpan_impor(h, c, lap, file.filename, u["email"])
    return {"pesan": "Data tersimpan.", "laporan": lap}


@app.get("/api/imports")
def riwayat_impor(u=Depends(pengguna)):
    return db.q("SELECT id, filename, total_rows, price_rows, missing_price, CAST(date_from AS TEXT) AS date_from, "
                "CAST(date_to AS TEXT) AS date_to, note, imported_by, CAST(imported_at AS TEXT) AS imported_at "
                "FROM import_history ORDER BY id DESC LIMIT 50")


# ---------- dashboard dan eksplorasi ----------
def _minggu(h):
    return h.resample("W").mean().ffill()


@app.get("/api/series")
def series(commodity: str, agg: str = "weekly", start: str | None = None, end: str | None = None, u=Depends(pengguna)):
    r = db.q("SELECT CAST(p.date AS TEXT) AS date, p.price_rp FROM prices p WHERE p.commodity_id = :c ORDER BY p.date", c=commodity)
    if not r:
        raise HTTPException(404, "Komoditas tidak ditemukan.")
    s = pd.Series([x["price_rp"] for x in r], index=pd.to_datetime([x["date"] for x in r]))
    if start:
        s = s[s.index >= start]
    if end:
        s = s[s.index <= end]
    if agg == "weekly":
        s = s.resample("W").mean().dropna()
    elif agg == "monthly":
        s = s.resample("MS").mean().dropna()
    return [{"date": str(i.date()), "price": round(float(v))} for i, v in s.items()]


def potong(d, start, end):
    """Ambil baris dalam rentang tanggal (inklusif); None berarti tanpa batas."""
    return d.loc[str(start) if start else None:str(end) if end else None] if len(d) else d


def minimal_90_hari(h):
    if h.empty or (h.index[-1] - h.index[0]).days < 89:
        raise HTTPException(400, "Pilih rentang minimal 3 bulan untuk analisis ini.")


@app.get("/api/summary")
def ringkasan(tahun: int | None = None, musim: str | None = None, start: date | None = None, end: date | None = None, u=Depends(pengguna)):
    h, c = df_harga(), df_cuaca()
    h, c = potong(h, start, end), potong(c, start, end)
    if h.empty:
        return []
    out = []
    ms = c["season"].reindex(h.index) if len(c) else pd.Series(index=h.index, dtype=object)
    for nm in h.columns:
        s = h[nm].dropna()
        w = _minggu(h[nm].dropna())
        f = s
        if tahun:
            f = f[f.index.year == tahun]
        if musim:
            f = f[ms.reindex(f.index) == musim]
        if f.empty or len(w) < 2:
            continue
        cid = db.q("SELECT id FROM commodities WHERE name = :n", n=nm)[0]["id"]
        sm = s.groupby(ms.reindex(s.index)).mean()
        out.append({"id": cid, "name": nm, "last": int(s.iat[-1]), "last_date": str(s.index[-1].date()),
                    "avg": round(float(f.mean())), "min": int(f.min()), "max": int(f.max()),
                    "change4w": round(float((w.iat[-1] / w.iat[-5] - 1) * 100), 1) if len(w) > 5 else None,
                    "volatility": round(float(np.diff(np.log(w.values)).std()), 3),  # w minimal 2 minggu
                    "rainy_avg": round(float(sm.get("Hujan", np.nan))) if "Hujan" in sm else None,
                    "dry_avg": round(float(sm.get("Kemarau", np.nan))) if "Kemarau" in sm else None})
    return out


@app.get("/api/explore")
def eksplorasi(start: date | None = None, end: date | None = None, u=Depends(pengguna)):
    h = potong(df_harga(), start, end)
    minimal_90_hari(h)
    bln = h.resample("MS").mean()
    indeks = (bln / bln.groupby(bln.index.year).transform("mean") * 100).groupby(bln.index.month).mean()
    w = h.resample("W").mean().ffill()
    ret = np.log(w).diff()
    lonjak = (ret > ret.quantile(.9)).where(ret.notna()).groupby(ret.index.month).mean()
    return {"pola_bulanan": [{"month": int(m), **{k: round(float(v), 1) if pd.notna(v) else None for k, v in r.items()}} for m, r in indeks.iterrows()],
            "lonjakan": [{"month": int(m), **{k: round(float(v), 3) if pd.notna(v) else None for k, v in r.items()}} for m, r in lonjak.iterrows()],
            "catatan": "Indeks 100 = rata-rata tahun itu. Lonjakan = peluang minggu dengan kenaikan 10% terbesar."}


@app.get("/api/weather")
def cuaca(start: date | None = None, end: date | None = None, u=Depends(pengguna)):
    from scipy.stats import spearmanr
    c, h = potong(df_cuaca(), start, end), potong(df_harga(), start, end)
    minimal_90_hari(h)
    minimal_90_hari(c)
    bulanan = c.resample("MS").agg({"rain_mm": "sum", "temp_c": "mean", "humidity_pct": "mean"})
    hujan_w = df_cuaca()["rain_mm"].resample("W").sum()
    lag = []
    for nm in h.columns:
        w = np.log(h[nm].resample("W").mean()).diff()
        baris = {"komoditas": nm}
        for L in range(0, 5):
            x = pd.concat([w, hujan_w.shift(L)], axis=1).dropna()
            if len(x) < 3 or x.nunique().min() < 2:  # harga/hujan tidak berubah: korelasi tak terdefinisi
                baris[f"lag{L}"] = {"r": None, "p": None}
                continue
            r, p = spearmanr(x.iloc[:, 0], x.iloc[:, 1])
            baris[f"lag{L}"] = {"r": round(float(r), 3), "p": float(p)}
        lag.append(baris)
    sel = [b[f"lag{L}"] for b in lag for L in range(5) if b[f"lag{L}"]["p"] is not None]
    for s, p in zip(sel, analisis.holm([s["p"] for s in sel])):
        s["p"] = round(float(p), 3)
    nyata = sum(1 for b in lag for L in range(5) if b[f"lag{L}"]["p"] is not None and b[f"lag{L}"]["p"] < .05)
    return {"bulanan": [{"month": str(i.date()), "rain_mm": round(float(r.rain_mm), 1), "temp_c": round(float(r.temp_c), 1),
                          "humidity_pct": round(float(r.humidity_pct), 1)} for i, r in bulanan.iterrows()],
            "lag": lag, "jumlah_signifikan": nyata, "total_uji": sum(1 for b in lag for L in range(5) if b[f"lag{L}"]["p"] is not None),
            "catatan": "Korelasi antara curah hujan mingguan dan perubahan harga mingguan. Cuaca tidak dipakai sebagai fitur "
                       "prakiraan; dengan banyak uji, beberapa korelasi 'signifikan' bisa muncul karena kebetulan."}


@app.get("/api/analisis")
def analisis_q(start: date | None = None, end: date | None = None, u=Depends(pengguna)):
    h, c = potong(df_harga(), start, end), potong(df_cuaca(), start, end)
    if h.empty or c.empty or (h.index.max() - h.index.min()).days < 360:
        raise HTTPException(400, "Pilih rentang minimal satu tahun.")
    return analisis.hitung(h, c)


@app.get("/api/poc")
def kalender_poc(u=Depends(pengguna)):
    return db.q("SELECT month, score, price_rank, spike_rank, rain_rank, reason FROM poc_scores ORDER BY month")


@app.get("/api/region")
def wilayah(u=Depends(pengguna)):
    berkas = Path(__file__).with_name("seed") / "wilayah.xlsx"
    s = pd.read_excel(berkas, sheet_name="Source_Catalog").fillna("")
    sumber = [{"nama": str(x.source), "periode": str(x.period), "url": str(x.url)} for x in s[s.source_id.isin(["S06", "S07"])].itertuples()]
    return {"sumber": sumber, "profil": db.q("SELECT data_type, region, value, unit, note, source_id, data_status FROM region_data"),
            "panen": db.q("SELECT commodity, metric, unit, year, value, data_status FROM harvest_data ORDER BY commodity, metric, year"),
            "hujan_bulanan": db.q("SELECT CAST(date AS TEXT) AS date, rainy_days, rainfall_mm FROM weather_monthly ORDER BY date")}


# ---------- prakiraan ----------
def _kerjakan(jid, cids, model, horizon, oleh, sampai):
    ids = []
    try:
        for cid in cids:
            r = db.q("SELECT CAST(date AS TEXT) AS date, price_rp FROM prices WHERE commodity_id = :c ORDER BY date", c=cid)
            r = [x for x in r if not sampai or x["date"] <= sampai]
            db.run("UPDATE forecast_jobs SET message = :m WHERE id = :j", m=f"Melatih {cid}...", j=jid)
            out = forecast.jalankan([x["date"] for x in r], [x["price_rp"] for x in r], model, horizon)
            ids.append(simpan_run(cid, out, oleh))
        db.run("UPDATE forecast_jobs SET status='selesai', message='Selesai', run_ids=:r WHERE id=:j", r=json.dumps(ids), j=jid)
    except Exception as e:
        db.run("UPDATE forecast_jobs SET status='gagal', message=:m WHERE id=:j", m=str(e)[:300], j=jid)


def simpan_run(cid, out, oleh):
    db.run("INSERT INTO forecast_runs (commodity_id, model, horizon, data_until, mape, mae, rmse, naive_mape, evaluation, created_by) "
           "VALUES (:c,:m,:h,:d,:a,:b,:r,:n,:e,:u)",
           c=cid, m=out["model"], h=out["horizon"], d=out["data_until"], a=out["mape"], b=out["mae"], r=out["rmse"],
           n=out["naive_mape"], e=json.dumps(out["evaluation"]), u=oleh)
    rid = db.q("SELECT MAX(id) AS id FROM forecast_runs WHERE commodity_id = :c", c=cid)[0]["id"]
    db.run("INSERT INTO forecast_results (run_id, step, date, yhat, low, high) VALUES (:r,:s,:d,:y,:l,:h)",
           [{"r": rid, "s": x["step"], "d": x["date"], "y": x["yhat"], "l": x["low"], "h": x["high"]} for x in out["results"]])
    return rid


@app.post("/api/forecast/start")
def mulai_prakiraan(body: dict, u=Depends(admin)):
    model, horizon = body.get("model", "gabungan"), int(body.get("horizon", 12))
    if model not in forecast.MODEL:
        raise HTTPException(400, "Model tidak dikenal.")
    if horizon not in (4, 12):
        raise HTTPException(400, "Horizon harus 4 atau 12 minggu.")
    semua = [x["id"] for x in db.q("SELECT id FROM commodities")]
    cids = body.get("commodity_ids") or semua
    if any(c not in semua for c in cids):
        raise HTTPException(400, "Komoditas tidak dikenal.")
    sampai = body.get("sampai") or None
    if sampai:
        try:
            sampai = date.fromisoformat(sampai).isoformat()
        except (ValueError, TypeError):
            raise HTTPException(400, "Format tanggal tidak sah.")
    jid = uuid.uuid4().hex[:12]
    db.run("INSERT INTO forecast_jobs (id, status, message) VALUES (:j, 'berjalan', 'Mulai')", j=jid)
    threading.Thread(target=_kerjakan, args=(jid, cids, model, horizon, u["email"], sampai), daemon=True).start()
    return {"job": jid}


@app.get("/api/forecast/job/{jid}")
def job(jid: str, u=Depends(pengguna)):
    r = db.q("SELECT id, status, message, run_ids FROM forecast_jobs WHERE id = :j", j=jid)
    if not r:
        raise HTTPException(404, "Job tidak ditemukan.")
    r[0]["run_ids"] = json.loads(r[0]["run_ids"] or "[]")
    return r[0]


def _run(rid):
    r = db.q("SELECT r.id, r.commodity_id, c.name AS commodity, r.model, r.horizon, CAST(r.data_until AS TEXT) AS data_until, "
             "r.mape, r.mae, r.rmse, r.naive_mape, r.evaluation, r.created_by, CAST(r.created_at AS TEXT) AS created_at "
             "FROM forecast_runs r JOIN commodities c ON c.id = r.commodity_id WHERE r.id = :i", i=rid)
    if not r:
        raise HTTPException(404, "Prakiraan tidak ditemukan.")
    r = r[0]
    r["evaluation"] = json.loads(r["evaluation"] or "{}")
    r["results"] = db.q("SELECT step, CAST(date AS TEXT) AS date, yhat, low, high FROM forecast_results WHERE run_id = :i ORDER BY step", i=rid)
    return r


@app.get("/api/runs")
def daftar_run(commodity: str | None = None, sampai: date | None = None, u=Depends(pengguna)):
    sql = ("SELECT r.id, r.commodity_id, c.name AS commodity, r.model, r.horizon, CAST(r.data_until AS TEXT) AS data_until, "
           "r.mape, r.naive_mape, CAST(r.created_at AS TEXT) AS created_at FROM forecast_runs r "
           "JOIN commodities c ON c.id = r.commodity_id ")
    if commodity:
        urut = "WHERE r.commodity_id = :c ORDER BY r.data_until DESC, r.id DESC"
        if not sampai:
            return db.q(sql + urut + " LIMIT 50", c=commodity)
        h = potong(df_harga(), None, sampai)
        if h.empty:
            return []
        akhir = forecast.mingguan(h.index, h.iloc[:, 0].ffill().values).index[-1].date().isoformat()
        return [x for x in db.q(sql + urut, c=commodity) if x["data_until"] == akhir]
    return db.q(sql + "ORDER BY r.id DESC LIMIT 50")


@app.get("/api/runs/{rid}")
def detail_run(rid: int, u=Depends(pengguna)):
    return _run(rid)


@app.delete("/api/runs/{rid}")
def hapus_run(rid: int, u=Depends(admin)):
    db.run("DELETE FROM forecast_results WHERE run_id = :i", i=rid)
    if not db.run("DELETE FROM forecast_runs WHERE id = :i", i=rid):
        raise HTTPException(404, "Prakiraan tidak ditemukan.")
    return {"pesan": "Dihapus."}


@app.get("/api/evaluation")
def evaluasi(u=Depends(admin)):
    """Evaluasi terbaru tiap komoditas; hanya Admin data."""
    out = []
    for r in db.q("SELECT MAX(id) AS id FROM forecast_runs GROUP BY commodity_id"):
        x = _run(r["id"])
        out.append({k: x[k] for k in ("id", "commodity", "model", "horizon", "data_until", "evaluation", "created_at")})
    return out


@app.get("/api/accuracy")
def akurasi(u=Depends(admin)):
    """Bandingkan prakiraan tersimpan dengan harga aktual yang sudah masuk setelahnya."""
    out = []
    for r in db.q("SELECT id, commodity_id FROM forecast_runs ORDER BY id DESC LIMIT 20"):
        x = _run(r["id"])
        s = pd.Series({d["date"]: d["price"] for d in series(r["commodity_id"], "weekly", u=u)})
        baris = [{"date": h["date"], "yhat": h["yhat"], "aktual": s.get(h["date"])} for h in x["results"]]
        baris = [b for b in baris if b["aktual"]]
        if baris:
            mape = float(np.mean([abs(b["aktual"] - b["yhat"]) / b["aktual"] for b in baris]) * 100)
            out.append({"run": r["id"], "komoditas": x["commodity"], "titik": len(baris), "mape": round(mape, 1)})
    return out


@app.get("/api/report/{rid}")
def laporan_pdf(rid: int, u=Depends(pengguna)):
    x = _run(rid)
    riwayat = series(x["commodity_id"], "weekly", end=x["data_until"], u=u)[-52:]
    pdf = laporan.buat_pdf(x, x["commodity"], riwayat, x["results"], x["evaluation"], kalender_poc(u))
    return Response(pdf, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="prakiraan_{x["commodity_id"]}_{rid}.pdf"'})


# ---------- web (mode lokal) ----------
_web = ROOT / "web"
if _web.exists():
    app.mount("/", StaticFiles(directory=_web, html=True), name="web")
