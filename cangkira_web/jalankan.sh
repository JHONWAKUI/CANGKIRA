#!/usr/bin/env bash
# Menjalankan CANGKIRA mode lokal (SQLite, tanpa login). Buka http://localhost:8000
set -e
cd "$(dirname "$0")/engine"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
if [ ! -d web ] && command -v npm >/dev/null; then (cd ../web-source && npm install && npm run build); fi
uvicorn main:app --host 0.0.0.0 --port 8000
