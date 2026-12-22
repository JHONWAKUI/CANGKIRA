"""Pembanding: model scikit-learn asli CANGKIRA (pipeline.py) pada titik ramal YANG SAMA dengan 03_mllib.py.

Tujuan: membandingkan MLlib dan scikit-learn secara adil (origin, fitur, target, definisi MAPE sama).
Pakai: python spark/pembanding_sklearn.py [--hasil spark/hasil_mllib.json]   (origin dibaca dari berkas hasil MLlib)
Keluaran: spark/hasil_sklearn.json
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge

AKAR = Path(__file__).resolve().parent.parent
H = 12


def fitur(y, tgl, t, h):
    b = y[t]
    minggu = (tgl[0] + pd.Timedelta(weeks=t + h)).isocalendar()[1]
    f = [y[t - k] / b for k in (1, 2, 3, 4, 8, 12)]
    f += [y[t - 7:t + 1].mean() / b, y[t - 25:t + 1].mean() / b,
          y[t + h - 52] / y[t - 52] if t >= 52 else 1.0, np.sin(2 * np.pi * minggu / 52), np.cos(2 * np.pi * minggu / 52)]
    return f


def ramal(y, tgl, akhir):
    """Salinan logika pipeline.py: Naive(0) + Ridge + GBT (huber), hanya memakai y[:akhir]."""
    t, hasil = akhir - 1, []
    for h in range(1, H + 1):
        X = [fitur(y, tgl, s, h) for s in range(26, akhir - h)]
        Y = [y[s + h] / y[s] - 1 for s in range(26, akhir - h)]
        x = [fitur(y, tgl, t, h)]
        r = Ridge(alpha=1.0).fit(X, Y).predict(x)[0]
        g = GradientBoostingRegressor(n_estimators=60, max_depth=2, learning_rate=.05, loss="huber", random_state=0).fit(X, Y).predict(x)[0]
        hasil.append((y[t] * (1 + r), y[t] * (1 + g), y[t] * (1 + (r + g) / 3)))
    return np.array(hasil)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hasil", default=str(AKAR / "spark" / "hasil_mllib.json"))
    a = ap.parse_args()
    origin = json.loads(Path(a.hasil).read_text(encoding="utf-8"))["catatan"]["origin"]
    d = pd.read_csv(AKAR / "data_bigdata" / "harga_long.csv", parse_dates=["tanggal"])
    w = d.pivot(index="tanggal", columns="komoditas", values="harga_rp").resample("W").mean().ffill().bfill()
    tgl, n = w.index, len(w)
    out = {}
    for horizon in (4, 12):
        per = {}
        for k in w.columns:
            y = w[k].values
            galat = {m: [] for m in ("naive", "ridge", "gbt", "gabungan")}
            for o in origin:
                p = ramal(y, tgl, o)
                akt = y[o:o + H]
                for j, m in enumerate(("ridge", "gbt", "gabungan")):
                    galat[m].append(np.abs(akt - p[:, j])[:horizon] / akt[:horizon])
                galat["naive"].append(np.abs(akt - y[o - 1])[:horizon] / akt[:horizon])
            per[k] = {m: round(float(np.mean(v)) * 100, 1) for m, v in galat.items()}
        rata = {m: round(sum(v[m] for v in per.values()) / len(per), 1) for m in ("naive", "ridge", "gbt", "gabungan")}
        out[f"{horizon}_minggu"] = {"per_komoditas": per, "rata_rata_6_komoditas_mape": rata}
        print(f"\nMAPE sklearn, horizon 1..{horizon} (origin {origin})")
        for k, v in per.items():
            print(f"{k:24s}" + "".join(f"{v[m]:9.1f}" for m in ("naive", "ridge", "gbt", "gabungan")))
        print(f"{'RATA-RATA':24s}" + "".join(f"{rata[m]:9.1f}" for m in ("naive", "ridge", "gbt", "gabungan")))
    (AKAR / "spark" / "hasil_sklearn.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
