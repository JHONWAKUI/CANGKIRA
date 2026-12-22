"""Skor komposit bulan promosi POC: indeks harga, lonjakan mingguan, dan musim hujan.
Ini aturan penilaian (bukan ramalan penjualan)."""
import numpy as np
import pandas as pd

BULAN = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()


def skor_poc(harga: pd.DataFrame, musim: pd.Series):
    """harga: indeks tanggal, kolom = komoditas. musim: indeks tanggal, nilai 'Hujan'/'Kemarau'."""
    w = harga.resample("W").mean().ffill()
    ret = np.log(w).diff()
    lonjak = (ret > ret.quantile(.9)).where(ret.notna())
    bln = harga.resample("MS").mean()
    indeks = bln / bln.groupby(bln.index.year).transform("mean") * 100
    ms = musim.resample("MS").agg(lambda s: s.mode().iat[0] if len(s.dropna()) else None)
    hujan = (ms == "Hujan").groupby(ms.index.month).mean()
    a = indeks.groupby(indeks.index.month).mean().rank(pct=True)
    b = lonjak.groupby(lonjak.index.month).mean().rank(pct=True)
    c = hujan.rank(pct=True)
    pa, pb = a.mean(axis=1), b.mean(axis=1)
    skor = ((a + b).add(c, axis=0) / 3).mean(axis=1)
    hasil = []
    for m, v in skor.items():
        faktor = {"harga": float(pa[m]), "lonjakan": float(pb[m]), "hujan": float(c[m])}
        kuat = [k for k, x in sorted(faktor.items(), key=lambda t: -t[1]) if x >= .6]
        label = {"harga": "indeks harga tinggi", "lonjakan": "sering terjadi lonjakan harga", "hujan": "musim hujan"}
        alasan = ("Didorong oleh " + ", ".join(label[k] for k in kuat) + ".") if kuat else "Tidak ada faktor yang menonjol."
        hasil.append({"month": int(m), "score": round(float(v), 3), "price_rank": round(faktor["harga"], 3),
                      "spike_rank": round(faktor["lonjakan"], 3), "rain_rank": round(faktor["hujan"], 3),
                      "reason": alasan})
    return hasil
