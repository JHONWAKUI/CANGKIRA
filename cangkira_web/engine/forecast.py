"""Mesin prakiraan harga mingguan.
Model: Naive, Ridge, Gradient-Boosted Trees (GBT), dan Gabungan (rata-rata ketiganya).
Pola Strategy: setiap model adalah satu kunci pada hasil `ramal_semua`, sehingga mudah ditukar.
Data latih selalu hanya data sebelum titik ramal (tanpa kebocoran data masa depan)."""
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge

H = 12                      # horizon maksimum (minggu)
UJI = 52                    # panjang periode uji mundur (minggu)
LANGKAH = 4                 # titik uji digeser tiap 4 minggu
MODEL = {"gabungan": "Gabungan (Naive + Ridge + GBT)", "naive": "Naive (harga terakhir)",
         "ridge": "Ridge Regression", "gbt": "Gradient-Boosted Trees"}


def mingguan(tanggal, harga) -> pd.Series:
    s = pd.Series(np.asarray(harga, float), index=pd.to_datetime(tanggal)).sort_index()
    return s.resample("W").mean().ffill().bfill()


def fitur(y, tgl, t, h):
    b = y[t]
    minggu = (tgl[0] + pd.Timedelta(weeks=t + h)).isocalendar()[1]
    f = [y[t - k] / b for k in (1, 2, 3, 4, 8, 12)]
    f += [y[t - 7:t + 1].mean() / b, y[t - 25:t + 1].mean() / b,
          y[t + h - 52] / y[t - 52] if t >= 52 else 1.0,
          np.sin(2 * np.pi * minggu / 52), np.cos(2 * np.pi * minggu / 52)]
    return f


def ramal_semua(y, tgl, akhir, hmax=H):
    """Ramalan semua model memakai y[:akhir]. Kembalikan dict nama -> array panjang hmax."""
    t = akhir - 1
    r_all, g_all = [], []
    for h in range(1, hmax + 1):
        idx = range(26, akhir - h)
        X = [fitur(y, tgl, s, h) for s in idx]
        Y = [y[s + h] / y[s] - 1 for s in idx]
        x = [fitur(y, tgl, t, h)]
        r_all.append(Ridge(alpha=1.0).fit(X, Y).predict(x)[0])
        g_all.append(GradientBoostingRegressor(n_estimators=60, max_depth=2, learning_rate=.05,
                                               loss="huber", random_state=0).fit(X, Y).predict(x)[0])
    r, g = np.array(r_all), np.array(g_all)
    return {"naive": np.full(hmax, y[t]), "ridge": y[t] * (1 + r), "gbt": y[t] * (1 + g),
            "gabungan": y[t] * (1 + (r + g) / 3)}


def uji_mundur(y, tgl, langkah=LANGKAH, uji=UJI, hmax=H):
    """Uji titik bergulir pada `uji` minggu terakhir. Kembalikan galat relatif per model dan metrik."""
    n = len(y)
    asal = list(range(n - uji, n - hmax + 1, langkah))
    nama = ["naive", "ridge", "gbt", "gabungan", "musiman"]
    galat = {m: [[] for _ in range(hmax)] for m in nama}
    absr = {m: [[] for _ in range(hmax)] for m in nama}
    for o in asal:
        p = ramal_semua(y, tgl, o, hmax)
        p["musiman"] = np.array([y[o - 1 + h - 52] for h in range(1, hmax + 1)])
        for m in nama:
            for h in range(hmax):
                a = y[o + h]
                galat[m][h].append((a - p[m][h]) / a)
                absr[m][h].append(a - p[m][h])
    metrik = {}
    for k in (4, 12):
        if k > hmax:
            continue
        metrik[str(k)] = {}
        for m in nama:
            e = np.array(galat[m][:k])
            s = np.array(absr[m][:k])
            metrik[str(k)][m] = {"mape": round(float(np.abs(e).mean() * 100), 1),
                                 "mae": round(float(np.abs(s).mean())),
                                 "rmse": round(float(np.sqrt((s ** 2).mean())))}
    return np.array(galat["gabungan"]), metrik, len(asal)


def jalankan(tanggal, harga, model="gabungan", horizon=12, langkah=LANGKAH):
    """Prakiraan penuh satu komoditas. Kembalikan dict siap simpan."""
    if model not in MODEL:
        raise ValueError(f"Model tidak dikenal: {model}")
    s = mingguan(tanggal, harga)
    y, tgl, n = s.values, s.index, len(s)
    if n < 110:
        raise ValueError("Butuh minimal 110 minggu data untuk prakiraan.")
    err, metrik, titik = uji_mundur(y, tgl, langkah=langkah)
    p = ramal_semua(y, tgl, n)[model][:horizon]
    # rentang 80%: persentil 10 dan 90 galat uji mundur model Gabungan (perkiraan kasar)
    hasil = []
    for h in range(horizon):
        lo = float(p[h] / (1 - np.quantile(err[h], .1)))
        hi = float(p[h] / (1 - np.quantile(err[h], .9)))
        yh = float(p[h])
        lo, hi = min(lo, hi, yh), max(lo, hi, yh)
        hasil.append({"step": h + 1, "date": str((tgl[-1] + pd.Timedelta(weeks=h + 1)).date()),
                      "yhat": round(yh), "low": round(lo), "high": round(hi)})
    k = "4" if horizon <= 4 else "12"
    return {"model": model, "horizon": horizon, "data_until": str(tgl[-1].date()),
            "results": hasil, "evaluation": {"metrik": metrik, "titik_uji": titik},
            "mape": metrik[k][model]["mape"], "mae": metrik[k][model]["mae"],
            "rmse": metrik[k][model]["rmse"], "naive_mape": metrik[k]["naive"]["mape"]}
