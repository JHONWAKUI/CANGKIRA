"""Autentikasi. Mode lokal: login dua akun contoh (matikan dengan LOGIN_LOKAL=0). Mode Supabase: token JWT Supabase diverifikasi
ke Supabase Auth, lalu peran (admin/pengurus) dibaca dari tabel profiles."""
import os
import secrets
import time
import httpx
from fastapi import Header, HTTPException, Depends
import db

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "")
# online selalu wajib login (tanpa SUPABASE_URL semua akses ditolak, bukan terbuka)
LOKAL = not db.ONLINE
if os.getenv("DEPLOY") == "1" and LOKAL and not (os.getenv("SANDI_ADMIN") and os.getenv("SANDI_PENGURUS")):
    raise RuntimeError("Server online: isi SANDI_ADMIN dan SANDI_PENGURUS, atau DATABASE_URL Supabase.")
WAJIB_LOGIN = db.ONLINE or os.getenv("LOGIN_LOKAL", "1") == "1"
AKUN_LOKAL = {"admin@cangkira.local": (os.getenv("SANDI_ADMIN", "admin123"), "admin"),
              "pengurus@cangkira.local": (os.getenv("SANDI_PENGURUS", "pengurus123"), "pengurus")}
_sesi: dict = {}


def masuk_lokal(email: str, sandi: str) -> str:
    akun = AKUN_LOKAL.get(email.strip().lower())
    if not LOKAL or not akun or not secrets.compare_digest(akun[0].encode(), sandi.encode()):
        raise HTTPException(401, "Email atau kata sandi salah.")
    token = secrets.token_urlsafe(32)
    _sesi[token] = (time.time() + 12 * 3600, {"id": email, "email": email.strip().lower(), "role": akun[1]})
    return token


def keluar_lokal(authorization: str):
    _sesi.pop(authorization.removeprefix("Bearer ").strip(), None)
_cache: dict = {}


def pengguna(authorization: str = Header("")):
    if not WAJIB_LOGIN:
        return {"id": "lokal", "email": "lokal", "role": "admin"}
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(401, "Silakan masuk dulu.")
    if LOKAL:
        s = _sesi.get(token)
        if s and s[0] > time.time():
            return s[1]
        raise HTTPException(401, "Sesi berakhir. Silakan masuk lagi.")
    ada = _cache.get(token)
    if ada and ada[0] > time.time():
        return ada[1]
    try:
        r = httpx.get(f"{SUPABASE_URL}/auth/v1/user", timeout=10,
                      headers={"apikey": SUPABASE_ANON_KEY, "Authorization": f"Bearer {token}"})
    except httpx.HTTPError:
        raise HTTPException(503, "Layanan login tidak dapat dihubungi.")
    if r.status_code != 200:
        raise HTTPException(401, "Sesi tidak sah atau kedaluwarsa.")
    u = r.json()
    baris = db.q("SELECT role FROM profiles WHERE user_id = :u", u=u["id"])
    info = {"id": u["id"], "email": u.get("email", ""), "role": baris[0]["role"] if baris else "pengurus"}
    _cache[token] = (time.time() + 60, info)
    return info


def admin(u=Depends(pengguna)):
    if u["role"] != "admin":
        raise HTTPException(403, "Hanya Admin data yang boleh melakukan ini.")
    return u
