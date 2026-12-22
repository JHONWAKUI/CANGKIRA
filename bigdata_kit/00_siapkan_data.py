"""Siapkan data untuk seluruh praktikum Big Data CANGKIRA.

Membaca data/harga.xlsx (proyek CANGKIRA) lalu menulis ke data_bigdata/:
  - harga_long.csv    : tanggal,komoditas,harga_rp  (baris tanpa harga tetap ada, harga kosong)
  - cuaca_harian.csv  : tanggal,musim,suhu_c,kelembapan_pct,hujan_mm
  - harga_long.jsonl  : isi sama dengan harga_long.csv, satu JSON per baris
  - kata.txt          : teks kecil untuk praktikum WordCount (minggu 3)

Aturan data (sama dengan pipeline.py):
  * "-" dan sel kosong menjadi KOSONG, tidak diinterpolasi.
  * Jika semua harga < 1000, file dianggap dalam ribuan rupiah, dikali 1.000.

Pakai: python 00_siapkan_data.py [jalur/harga.xlsx]
"""
import json
import sys
from pathlib import Path

import pandas as pd

KELUAR = Path(__file__).resolve().parent / "data_bigdata"


def siapkan(jalur_xlsx: str) -> None:
    d = pd.read_excel(jalur_xlsx)
    kolom = [c for c in d.columns if c.startswith("Harga_") and "Kelompok" not in c]
    d["Tanggal"] = pd.to_datetime(d["Tanggal"])
    if d["Tanggal"].duplicated().any():
        sys.exit("Tanggal ganda ditemukan, perbaiki data dulu.")
    d[kolom] = d[kolom].apply(pd.to_numeric, errors="coerce")  # "-" -> NaN
    if d[kolom].max().max() < 1000:
        d[kolom] = d[kolom] * 1000
    KELUAR.mkdir(exist_ok=True)

    panjang = d.melt(id_vars="Tanggal", value_vars=kolom, var_name="komoditas", value_name="harga_rp")
    panjang["komoditas"] = (panjang["komoditas"].str.replace("Harga_", "", regex=False)
                            .str.replace("_Ukuran_Sedang", "", regex=False))
    panjang = panjang.sort_values(["komoditas", "Tanggal"])
    panjang["tanggal"] = panjang["Tanggal"].dt.strftime("%Y-%m-%d")
    panjang["harga_rp"] = panjang["harga_rp"].round().astype("Int64")
    panjang = panjang[["tanggal", "komoditas", "harga_rp"]]
    panjang.to_csv(KELUAR / "harga_long.csv", index=False)
    with open(KELUAR / "harga_long.jsonl", "w", encoding="utf-8") as f:
        for r in panjang.itertuples(index=False):
            f.write(json.dumps({"tanggal": r.tanggal, "komoditas": r.komoditas,
                                "harga_rp": None if pd.isna(r.harga_rp) else int(r.harga_rp)},
                               ensure_ascii=False) + "\n")

    cuaca = pd.DataFrame({
        "tanggal": d["Tanggal"].dt.strftime("%Y-%m-%d"), "musim": d["Musim"],
        "suhu_c": d["Suhu_Udara_C"], "kelembapan_pct": d["Kelembapan_Relatif_Persen"],
        "hujan_mm": d["Curah_Hujan_Mm"]})
    cuaca.to_csv(KELUAR / "cuaca_harian.csv", index=False)

    # teks kecil untuk WordCount: satu baris per hari berisi nama komoditas yang punya harga
    with open(KELUAR / "kata.txt", "w", encoding="utf-8") as f:
        for r in panjang[panjang.harga_rp.notna()].groupby("tanggal")["komoditas"]:
            f.write(" ".join(r[1].str.replace(" ", "_")) + "\n")

    print(f"harga_long.csv : {len(panjang)} baris ({panjang.harga_rp.notna().sum()} berharga)")
    print(f"cuaca_harian.csv: {len(cuaca)} baris")
    print(f"Tersimpan di {KELUAR}")


if __name__ == "__main__":
    siapkan(sys.argv[1] if len(sys.argv) > 1 else "data/harga.xlsx")
