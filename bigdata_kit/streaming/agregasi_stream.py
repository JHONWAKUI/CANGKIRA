"""Logika agregasi streaming yang dipakai bersama (Kafka dan uji lokal).

Structured Streaming: baca aliran JSON harga, hitung per komoditas jumlah pesan, rata-rata dan harga terakhir
(running aggregate). Mode keluaran 'complete'.
"""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType, StringType, StructField, StructType

SKEMA = StructType([StructField("tanggal", StringType()), StructField("komoditas", StringType()),
                    StructField("harga_rp", DoubleType())])


def agregasi(df_json: DataFrame) -> DataFrame:
    """df_json: kolom tanggal, komoditas, harga_rp (sudah di-parse)."""
    return (df_json.filter(F.col("harga_rp").isNotNull())
            .groupBy("komoditas")
            .agg(F.count("*").alias("pesan"), F.round(F.avg("harga_rp"), 2).alias("rata2"),
                 F.max("tanggal").alias("tanggal_terakhir")))
