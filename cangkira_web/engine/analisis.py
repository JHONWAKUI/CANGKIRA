"""Analisis Q1-Q4 mengikuti metode laporan proyek (mingguan, Spearman, Holm, Mann-Whitney, Kruskal-Wallis)."""
import numpy as np
import pandas as pd
from scipy import stats

BL = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()


def holm(p):
    p = np.asarray(p, float)
    urut = np.argsort(p)
    out = np.empty(len(p))
    out[urut] = np.minimum(1, np.maximum.accumulate(p[urut] * np.arange(len(p), 0, -1)))
    return out


def hitung(h: pd.DataFrame, d: pd.DataFrame):
    """h: harga harian per komoditas; d: cuaca harian (season, temp_c, humidity_pct, soil_moisture, rain_mm)."""
    w = h.resample("W").mean()
    cw = d.resample("W").agg({"temp_c": "mean", "humidity_pct": "mean", "soil_moisture": "mean", "rain_mm": "sum"})
    r = np.log(w / w.shift(1))

    def uji(var, lag, k):
        z = pd.concat([cw[var].shift(lag), r[k]], axis=1).dropna()
        s = stats.spearmanr(z.iloc[:, 0], z.iloc[:, 1])
        return {"komoditas": k, "cuaca": var, "lag": lag, "rho": float(s.statistic), "p": float(s.pvalue)}

    def keluarga(baris):
        for b, p in zip(baris, holm([b["p"] for b in baris])):
            b["p_holm"] = float(p)
        return {"total": len(baris), "nyata": sum(b["p_holm"] < .05 for b in baris),
                "teratas": sorted(baris, key=lambda b: -abs(b["rho"]))[:5]}

    q1u = keluarga([uji(v, 0, k) for k in h for v in ("temp_c", "humidity_pct")])
    q2 = keluarga([uji(v, l, k) for k in h for v in ("rain_mm", "soil_moisture", "humidity_pct") for l in range(5)])
    q1 = [{"komoditas": k, "rata": float(h[k].mean()), "min": float(h[k].min()), "maks": float(h[k].max()),
           "volatilitas": float(r[k].std()), "indeks": float(w[k].dropna().iloc[-1] / w[k].dropna().iloc[0] * 100)} for k in h]

    bln = h.resample("MS").mean()
    musim = d["season"].resample("MS").agg(lambda s: s.mode().iat[0] if len(s.dropna()) else None).reindex(bln.index)
    q3 = []
    for k in h:
        a, b = bln[k][musim == "Hujan"].dropna(), bln[k][musim != "Hujan"].dropna()
        u = stats.mannwhitneyu(a, b)
        g = [bln[k][bln.index.quarter == i].dropna() for i in range(1, 5)]
        q3.append({"komoditas": k, "hujan": float(a.mean()), "kemarau": float(b.mean()), "p": float(u.pvalue),
                   "rank_biserial": float(2 * u.statistic / (len(a) * len(b)) - 1), "p_kw": float(stats.kruskal(*g).pvalue)})
    for b, p, pk in zip(q3, holm([x["p"] for x in q3]), holm([x["p_kw"] for x in q3])):
        b["p_holm"], b["p_kw_holm"] = float(p), float(pk)

    def lonjakan(q):
        f = (r > r.quantile(q)).astype(float).where(r.notna())
        return f.groupby(f.index.month).mean()
    s90, s95 = lonjakan(.90), lonjakan(.95)

    indeks = (bln / bln.groupby(bln.index.year).transform("mean") * 100).groupby(bln.index.month).mean()
    hujan = (musim == "Hujan").astype(float).groupby(musim.index.month).mean().rank(pct=True)
    skor = {n: (a * indeks.rank(pct=True) + b * s90.rank(pct=True)).add(c * hujan, axis=0).mean(axis=1)
            for n, (a, b, c) in {"baseline": (1/3, 1/3, 1/3), "harga": (.5, .3, .2), "lonjakan": (.2, .5, .3)}.items()}
    q4 = [{"bulan": BL[m - 1], **{n: float(s[m]) for n, s in skor.items()}} for m in skor["baseline"].index]

    goyang = max(q1, key=lambda x: x["volatilitas"])
    stabil = min(q1, key=lambda x: x["volatilitas"])
    top = [x["bulan"] for x in sorted(q4, key=lambda x: -x["baseline"])[:3]]
    beda = [x["komoditas"] for x in q3 if x["p_holm"] < .05]
    insight = [
        f"{goyang['komoditas']} paling berfluktuasi; {stabil['komoditas']} paling stabil.",
        f"Cuaca dan perubahan harga: {q2['nyata']} dari {q2['total']} uji lag bermakna.",
        "Harga musim hujan dan kemarau berbeda nyata pada " + (", ".join(beda) if beda else "tidak satu pun komoditas") + ".",
        f"Waktu promosi POC yang disarankan: {', '.join(top)}.",
    ]
    bulanan = [{"bulan": str(i.date())[:7], "musim": musim[i], **{k: (None if pd.isna(v) else round(float(v))) for k, v in x.items()}}
               for i, x in bln.iterrows()]
    # EDA dan statistik (rincian kegiatan Data Analyst)
    eda, uji = [], []
    for k in h:
        x = h[k].dropna()
        q1_, q3_ = x.quantile([.25, .75])
        luar = int(((x < q1_ - 1.5 * (q3_ - q1_)) | (x > q3_ + 1.5 * (q3_ - q1_))).sum())
        frek, tepi = np.histogram(x, bins=10)
        eda.append({"komoditas": k, "mean": float(x.mean()), "median": float(x.median()), "modus": float(x.mode().iat[0]),
                    "std": float(x.std()), "kosong": int(len(d) - len(x)), "outlier": luar,
                    "histogram": [{"harga": f"{tepi[i] / 1000:.0f}rb", "hari": int(n)} for i, n in enumerate(frek)]})
        a, b = bln[k][musim == "Hujan"].dropna(), bln[k][musim != "Hujan"].dropna()
        mw = d["season"].resample("W").agg(lambda s: s.mode().iat[0] if len(s.dropna()) else None)
        z = r[k].dropna()
        chi = stats.chi2_contingency(pd.crosstab(mw.reindex(z.index), z > z.quantile(.9)))
        xy = pd.concat([r[k], cw], axis=1).dropna()
        y, X = xy[k].to_numpy(), np.column_stack([np.ones(len(xy)), xy[cw.columns].to_numpy()])
        sisa = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
        r2 = 1 - (sisa ** 2).sum() / ((y - y.mean()) ** 2).sum()
        db1, db2 = X.shape[1] - 1, len(y) - X.shape[1]
        s1 = stats.linregress(xy["rain_mm"], y)
        uji.append({"komoditas": k, "t": float(stats.ttest_ind(a, b, equal_var=False).pvalue), "chi": float(chi.pvalue),
                    "r2_hujan": float(s1.rvalue ** 2), "p_hujan": float(s1.pvalue),
                    "r2": float(r2), "p_f": float(stats.f.sf(r2 / db1 / ((1 - r2) / db2), db1, db2))})
    for kunci in ("t", "chi", "p_hujan", "p_f"):
        for u_, p in zip(uji, holm([u_[kunci] for u_ in uji])):
            u_[kunci] = float(p)
    korel = r.corr(method="spearman")
    return {"eda": eda, "uji": uji, "korelasi": [{"komoditas": k, "nilai": [float(v) for v in korel[k]]} for k in korel], "audit": {"hari": len(d), "berharga": len(h), "kosong": len(d) - len(h),
                      "dari": str(d.index.min().date()), "sampai": str(d.index.max().date())},
            "insight": insight, "q1": q1, "q1_uji": q1u, "q2": q2, "q3": q3, "q4": q4,
            "lonjakan": [{"komoditas": k, "p90": [float(v) for v in s90[k].reindex(range(1, 13)).fillna(0)]} for k in h],
            "p95": [float(v) for v in s95.mean(axis=1).reindex(range(1, 13)).fillna(0)], "bulanan": bulanan}
