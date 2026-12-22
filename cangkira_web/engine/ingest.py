"""Baca dan validasi berkas harga (CSV/Excel). Fungsi murni: tidak menyentuh basis data."""
import re
import numpy as np
import pandas as pd


class ImporError(ValueError):
    """Galat validasi dengan pesan yang bisa ditampilkan ke pengguna."""


def slug(kolom: str) -> str:
    s = kolom.replace("Harga_", "").replace("_Ukuran_Sedang", "")
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def nama(kolom: str) -> str:
    return kolom.replace("Harga_", "").replace("_Ukuran_Sedang", "").replace("_", " ").strip()


def grup(nm: str) -> str:
    return "Bawang" if nm.lower().startswith("bawang") else "Cabai"


def baca_berkas(path_atau_buffer, filename: str) -> pd.DataFrame:
    f = filename.lower()
    if f.endswith(".csv"):
        return pd.read_csv(path_atau_buffer)
    if f.endswith((".xlsx", ".xls")):
        return pd.read_excel(path_atau_buffer)
    raise ImporError("Format berkas harus .xlsx atau .csv.")


def validasi(d: pd.DataFrame):
    """Kembalikan (harga_long, cuaca, laporan). Menolak berkas yang tidak sah."""
    d = d.copy()
    d.columns = [str(c).strip() for c in d.columns]
    kolom = [c for c in d.columns if c.startswith("Harga_") and "Kelompok" not in c]
    if "Tanggal" not in d or not kolom:
        raise ImporError("Kolom wajib: Tanggal dan minimal satu kolom Harga_<komoditas>.")
    d["Tanggal"] = pd.to_datetime(d["Tanggal"], errors="coerce")
    if d["Tanggal"].isna().any():
        baris = [int(i) + 2 for i in d.index[d["Tanggal"].isna()][:5]]
        raise ImporError(f"Tanggal tidak terbaca di baris {baris}.")
    ganda = d.index[d["Tanggal"].duplicated()]
    if len(ganda):
        raise ImporError(f"Tanggal ganda di baris {[int(i) + 2 for i in ganda[:5]]}. Berkas ditolak.")
    d[kolom] = d[kolom].apply(pd.to_numeric, errors="coerce")  # "-" menjadi kosong, tanpa interpolasi
    tak_terbaca = int(d[kolom].isna().sum().sum())
    if (d[kolom] < 0).any().any():
        raise ImporError("Ada harga bernilai negatif.")
    dikali = False
    if d[kolom].max().max() < 1000:  # berkas mentah menyimpan ribuan rupiah (31,25 = Rp31.250)
        d[kolom] = d[kolom] * 1000
        dikali = True
    d = d.sort_values("Tanggal")
    panjang = d.melt(id_vars="Tanggal", value_vars=kolom, var_name="kolom", value_name="price_rp").dropna()
    panjang["commodity_id"] = panjang["kolom"].map(slug)
    panjang["name"] = panjang["kolom"].map(nama)
    panjang["price_rp"] = panjang["price_rp"].round().astype(int)
    panjang["date"] = panjang["Tanggal"].dt.strftime("%Y-%m-%d")

    petakan = {"Suhu_Udara_C": "temp_c", "Kelembapan_Relatif_Persen": "humidity_pct",
               "Kelembapan_Tanah_Permukaan": "soil_moisture", "Curah_Hujan_Mm": "rain_mm", "Musim": "season"}
    cuaca = pd.DataFrame({"date": d["Tanggal"].dt.strftime("%Y-%m-%d")})
    for k, v in petakan.items():
        cuaca[v] = d[k].values if k in d else None
    if "rain_mm" in cuaca and (pd.to_numeric(cuaca["rain_mm"], errors="coerce") < 0).any():
        raise ImporError("Curah hujan tidak boleh negatif.")
    h = pd.to_numeric(cuaca["humidity_pct"], errors="coerce")
    if ((h < 0) | (h > 100)).any():
        raise ImporError("Kelembapan harus antara 0 dan 100.")
    lap = {"baris": len(d), "baris_harga": len(panjang), "harga_kosong": tak_terbaca,
           "dari": d["Tanggal"].min().strftime("%Y-%m-%d"), "sampai": d["Tanggal"].max().strftime("%Y-%m-%d"),
           "komoditas": [nama(c) for c in kolom], "dikali_1000": dikali}
    return panjang[["commodity_id", "name", "date", "price_rp"]], cuaca.replace({np.nan: None}), lap
