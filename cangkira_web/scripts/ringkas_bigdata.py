"""Ringkas hasil bigdata_kit menjadi web-source/src/bigdata.json. Jalankan ulang setelah latihan diulang."""
import json, re
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
KIT = WEB.parent / "bigdata_kit"
nama = lambda s: s.replace("_", " ")

mr = {}
for baris in (KIT / "mapreduce/contoh_output/part-r-00000").read_text().splitlines():
    kunci, nilai = baris.split("\t")[:2]
    kom, bulan = kunci.split("|")
    mr.setdefault(bulan, {"bulan": bulan})[nama(kom)] = round(float(nilai))

teks = (KIT / "spark/contoh_output_02_sql.txt").read_text().split("--- Q1")[0]
sql = [{"komoditas": nama(a), "hari": int(b), "rata": float(c), "min": float(d), "maks": float(e)}
       for a, b, c, d, e in re.findall(r"\|(\w+)\s*\|(\d+)\s*\|([\d.]+)\s*\|([\d.]+)\s*\|([\d.]+)\s*\|", teks)]

ml = json.loads((KIT / "spark/hasil_mllib.json").read_text())
model = []
for m in ["naive", "ridge", "gbt", "gabungan"]:
    r = {"model": m.title()}
    for h in ["4_minggu", "12_minggu"]:
        v = [x[f"mape_{m}"] for x in ml[h]["per_komoditas"].values()]
        r[h] = round(sum(v) / len(v), 1)
    model.append(r)

e2e = json.loads((KIT / "spark/hasil_e2e.json").read_text())
ramal = [{"komoditas": nama(f["commodity_id"]), "tanggal": f["target_date"], "yhat": f["yhat"]} for f in e2e["forecasts"]]
assert mr and sql and ramal, "Format keluaran kit berubah"
(WEB / "web-source/src/bigdata.json").write_text(json.dumps(
    {"mapreduce": [mr[k] for k in sorted(mr)], "sql": sql, "model": model, "run": e2e["model_run"], "ramal": ramal}))
