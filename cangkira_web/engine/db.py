"""Lapisan basis data (Repository). Satu kode untuk SQLite (lokal) dan PostgreSQL (Supabase).
Tanggal disimpan sebagai teks ISO YYYY-MM-DD di kedua mode agar kueri identik."""
import os
from decimal import Decimal
from pathlib import Path
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent


def _muat_env():
    f = ROOT / ".env"
    if f.exists():
        for baris in f.read_text(encoding="utf-8-sig").splitlines():
            k, _, v = baris.partition("=")
            if v.strip() and not k.startswith("#"):
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


_muat_env()
URL = os.getenv("DATABASE_URL") or f"sqlite:///{ROOT / 'cangkira.db'}"
if URL.startswith("postgres://"):
    URL = URL.replace("postgres://", "postgresql://", 1)
# SQLAlchemy 2.1 memilih psycopg v3 secara bawaan; yang dipasang psycopg2
if URL.startswith("postgresql://"):
    URL = URL.replace("postgresql://", "postgresql+psycopg2://", 1)
ONLINE = URL.startswith("postgresql")
# batch: ribuan baris data awal tidak dikirim satu per satu ke Supabase
engine = create_engine(URL, pool_pre_ping=True, future=True, **({"executemany_mode": "values_plus_batch"} if ONLINE else {}))


def init_db():
    """Mode lokal: buat tabel otomatis. Mode Supabase: skema dibuat lewat SQL Editor."""
    if not ONLINE:
        with engine.begin() as c:
            for stmt in (ROOT / "schema_sqlite.sql").read_text().split(";"):
                if stmt.strip():
                    c.execute(text(stmt))


def _bersih(v):
    if isinstance(v, (float, Decimal)):
        return None if v != v else float(v)
    return v


def q(sql, **p):
    """SELECT -> daftar dict."""
    with engine.connect() as c:
        # samakan PostgreSQL dengan SQLite: NUMERIC (Decimal) jadi float, NaN jadi None
        return [{k: _bersih(v) for k, v in r.items()} for r in c.execute(text(sql), p).mappings()]


def run(sql, rows=None, **p):
    """INSERT/UPDATE/DELETE; `rows` berupa daftar dict untuk eksekusi massal."""
    with engine.begin() as c:
        if rows is not None:
            if rows:
                rows = [{k: _bersih(v) for k, v in r.items()} for r in rows]
                c.execute(text(sql), rows)
        else:
            return c.execute(text(sql), p).rowcount
