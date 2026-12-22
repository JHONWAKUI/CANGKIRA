@echo off
rem Menjalankan CANGKIRA mode lokal (SQLite, tanpa login). Buka http://localhost:8000
cd /d "%~dp0engine"
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install -q -r requirements.txt -r requirements-bigdata.txt
if not exist web (cd ..\web-source && call npm install && call npm run build && cd ..\engine)
uvicorn main:app --host 0.0.0.0 --port 8000
