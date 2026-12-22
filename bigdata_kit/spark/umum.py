"""Fungsi bersama untuk skrip Spark: membuat SparkSession lokal dan menentukan jalur data."""
from pathlib import Path

from pyspark.sql import SparkSession

AKAR = Path(__file__).resolve().parent.parent
DATA = AKAR / "data_bigdata"


def buat_spark(nama: str, partisi: int = 4) -> SparkSession:
    """SparkSession mode lokal (local[*]). Di cluster, ganti master lewat spark-submit --master."""
    s = (SparkSession.builder.appName(nama).master("local[*]")
         .config("spark.sql.shuffle.partitions", str(partisi))
         .config("spark.ui.showConsoleProgress", "false")
         .getOrCreate())
    s.sparkContext.setLogLevel("ERROR")
    return s
