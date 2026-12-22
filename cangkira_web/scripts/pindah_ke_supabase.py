"""Pindahkan data dari SQLite lokal ke basis data lain (Supabase/PostgreSQL).
Pakai:  DATABASE_URL="postgresql://..." python scripts/pindah_ke_supabase.py [engine/cangkira.db]
Aman diulang: baris yang sudah ada dilewati (ON CONFLICT DO NOTHING)."""
import os
import sys
from pathlib import Path

from sqlalchemy import create_engine, text

URUTAN = ["commodities", "prices", "weather_daily", "import_history", "forecast_runs", "forecast_results",
          "poc_scores", "region_data", "harvest_data", "weather_monthly"]
BERIDENTITAS = {"import_history": "id", "forecast_runs": "id"}


def pindah(sumber_url: str, tujuan_url: str):
    src, dst = create_engine(sumber_url), create_engine(tujuan_url.replace("postgres://", "postgresql://", 1).replace("postgresql://", "postgresql+psycopg2://", 1))
    with src.connect() as s, dst.begin() as d:
        for tbl in URUTAN:
            baris = [dict(r) for r in s.execute(text(f"SELECT * FROM {tbl}")).mappings()]
            if baris:
                kol = list(baris[0])
                ov = "OVERRIDING SYSTEM VALUE " if tbl in BERIDENTITAS and dst.dialect.name == "postgresql" else ""
                d.execute(text(f"INSERT INTO {tbl} ({','.join(kol)}) {ov}VALUES ({','.join(':' + k for k in kol)}) ON CONFLICT DO NOTHING"), baris)
            if tbl in BERIDENTITAS and dst.dialect.name == "postgresql":
                d.execute(text(f"SELECT setval(pg_get_serial_sequence('{tbl}','id'), COALESCE((SELECT MAX(id) FROM {tbl}), 1))"))
            print(f"{tbl}: {len(baris)} baris")


if __name__ == "__main__":
    tujuan = os.getenv("DATABASE_URL")
    if not tujuan:
        sys.exit("Isi DATABASE_URL dengan alamat koneksi Supabase (Settings > Database > Connection string).")
    f = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "engine" / "cangkira.db")
    if not f.exists():
        sys.exit(f"Berkas {f} tidak ada. Jalankan mode lokal dulu agar data awal termuat.")
    pindah(f"sqlite:///{f}", tujuan)
