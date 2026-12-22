"""Menjalankan latihan bigdata_kit dari web. Hanya mode lokal; perintahnya tetap (tidak ada masukan pengguna)."""
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from importlib.util import find_spec
from pathlib import Path

WEB = Path(__file__).resolve().parents[1]
KIT = WEB.parent / "bigdata_kit"
LOG = KIT / "log_web"

# id: (nama, keterangan, argumen python atau None untuk MapReduce, butuh pyspark, berkas keluaran)
TUGAS = {
    "siapkan": ("Siapkan data", "Excel ke CSV dan JSONL", ["00_siapkan_data.py"], False, None),
    "mapreduce": ("MapReduce", "WordCount dan rata-rata bulanan", None, True, None),
    "rdd": ("Spark RDD", "RDD, cache, broadcast", ["spark/01_rdd.py"], True, "spark/contoh_output_01_rdd.txt"),
    "sql": ("Spark SQL", "DataFrame dan Parquet", ["spark/02_sql.py"], True, "spark/contoh_output_02_sql.txt"),
    "mllib": ("Spark MLlib", "Latih model, bisa beberapa menit", ["spark/03_mllib.py", "--langkah", "12", "--origin-maks", "4"], True, None),
    "klasifikasi": ("MLlib klasifikasi", "Harga naik atau tidak", ["spark/04_klasifikasi.py"], True, None),
    "mongo": ("MongoDB CRUD", "Database tiruan (mongomock)", ["mongodb/crud_demo.py", "--tiruan"], False, None),
    "stream": ("Spark Streaming", "Sumber lokal, tanpa Kafka", ["streaming/uji_streaming_lokal.py"], True, None),
    "e2e": ("Pipeline end-to-end", "CSV, Spark, MLlib (tanpa Kafka)", ["pipeline_end_to_end.py", "--tanpa-kafka", "--tanpa-mongo", "--horizon", "4"], True, None),
}
status: dict = {}
_kunci = threading.Lock()


def alasan() -> str:
    if not KIT.is_dir():
        return "Folder bigdata_kit tidak ada di server ini."
    return ""


def kurang(tid: str) -> str:
    if not TUGAS[tid][3]:
        return ""
    if not shutil.which("java"):
        return "Java 11/17 belum terpasang."
    if not find_spec("pyspark"):
        return "pyspark belum terpasang (pip install -r requirements-bigdata.txt)."
    return ""


def perintah(tid: str) -> list:
    args = TUGAS[tid][2]
    if args:
        return [[sys.executable, *args]]
    jars = Path(find_spec("pyspark").origin).parent / "jars"
    cp = os.pathsep.join([str(KIT / "mapreduce" / "cangkira-mr.jar")] + [str(j) for p in
                         ("hadoop-client-*", "slf4j-api-*", "log4j-*", "commons-logging-*") for j in jars.glob(p + ".jar")])
    dasar = ["java", "-Dlog4j2.configurationFile=mapreduce/log4j2.properties", "-cp", cp]
    for d in ("contoh_output", "contoh_output_wordcount"):
        shutil.rmtree(KIT / "mapreduce" / d, ignore_errors=True)
    return [dasar + ["WordCount", "data_bigdata/kata.txt", "mapreduce/contoh_output_wordcount"],
            dasar + ["AvgHargaBulanan", "data_bigdata/harga_long.csv", "mapreduce/contoh_output"]]


def _jalan(tid: str):
    mulai, ok = time.time(), False
    env = {**os.environ, "PYSPARK_PYTHON": sys.executable, "PYSPARK_DRIVER_PYTHON": sys.executable, "PYTHONIOENCODING": "utf-8"}
    out, err = LOG / f"{tid}.out", LOG / f"{tid}.err"
    try:
        with open(out, "w", encoding="utf-8") as o, open(err, "w", encoding="utf-8") as e:
            for cmd in perintah(tid):
                subprocess.run(cmd, cwd=KIT, env=env, stdout=o, stderr=e, timeout=1800, check=True)
        if TUGAS[tid][4]:
            shutil.copyfile(out, KIT / TUGAS[tid][4])
        # ringkasan butuh hasil semua proses; bila belum lengkap, proses ini tetap dianggap berhasil
        subprocess.run([sys.executable, str(WEB / "scripts" / "ringkas_bigdata.py")], check=False, capture_output=True, timeout=60)
        ok = True
    except Exception as x:
        with open(err, "a", encoding="utf-8") as e:
            e.write(f"\n{type(x).__name__}: {str(x)[:300]}")
    finally:
        status[tid] = {"status": "selesai" if ok else "gagal", "detik": round(time.time() - mulai)}
        _kunci.release()


def mulai(tid: str) -> str:
    """Mulai satu tugas. Kembalikan pesan galat, atau string kosong bila berjalan."""
    pesan = alasan() or kurang(tid)
    if pesan:
        return pesan
    if not _kunci.acquire(blocking=False):
        return "Masih ada tugas lain yang berjalan."
    LOG.mkdir(exist_ok=True)
    status[tid] = {"status": "berjalan", "detik": 0}
    threading.Thread(target=_jalan, args=(tid,), daemon=True).start()
    return ""


def _ekor(f: Path, n=4000) -> str:
    return f.read_text(encoding="utf-8", errors="replace")[-n:] if f.exists() else ""


def log(tid: str) -> str:
    return (_ekor(LOG / f"{tid}.out") + "\n" + _ekor(LOG / f"{tid}.err", 2000)).strip()


def hasil():
    f = WEB / "web-source" / "src" / "bigdata.json"
    return json.loads(f.read_text()) if f.exists() else None
