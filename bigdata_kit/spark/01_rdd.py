"""Praktikum minggu 5-6: Spark RDD.

Minggu 5: membaca CSV sebagai RDD, transformasi (map, filter, flatMap) dan action
          (count, collect, reduce), serta lazy evaluation.
Minggu 6: Paired RDD, reduceByKey vs groupByKey, cache(), broadcast variable, accumulator.

Pakai: python spark/01_rdd.py
"""
import time

from umum import DATA, buat_spark

spark = buat_spark("cangkira-rdd")
sc = spark.sparkContext

print("=" * 60, "\nMINGGU 5 - RDD dasar\n" + "=" * 60)
baris = sc.textFile(str(DATA / "harga_long.csv"))
judul = baris.first()
isi = baris.filter(lambda b: b != judul)             # transformasi (malas/lazy)
print("Jumlah partisi RDD      :", isi.getNumPartitions())
print("Jumlah baris data       :", isi.count())      # action -> pekerjaan baru dijalankan di sini
print("Contoh 3 baris          :", isi.take(3))

# map + filter: ambil (tanggal, komoditas, harga) yang hargnya ada
def parse(b):
    t, k, h = b.split(",")
    return t, k, (float(h) if h.strip() not in ("", "-") else None)

tiga = isi.map(parse)
berharga = tiga.filter(lambda r: r[2] is not None)
print("Baris berharga          :", berharga.count())
print("Harga tertinggi (reduce):", berharga.map(lambda r: r[2]).reduce(max))
# flatMap: pecah tanggal menjadi bagian-bagiannya, hitung jumlah tahun unik
tahun = isi.flatMap(lambda b: [b.split(",")[0][:4]]).distinct().collect()
print("Tahun dalam data        :", sorted(tahun))

print("\n" + "=" * 60, "\nMINGGU 6 - Paired RDD, cache, broadcast, accumulator\n" + "=" * 60)
daftar_komoditas = sc.broadcast(["Bawang_Merah", "Bawang_Putih", "Cabai_Merah_Besar",
                                 "Cabai_Merah_Keriting", "Cabai_Rawit_Hijau", "Cabai_Rawit_Merah"])
# Catatan: accumulator dalam transformasi dapat terhitung ganda bila RDD dihitung ulang (di sini aman: di-cache).
kosong = sc.accumulator(0)      # cacah baris tanpa harga ("-" atau kosong)
rusak = sc.accumulator(0)       # cacah baris dengan komoditas tidak dikenal


def pasangan(b):
    t, k, h = b.split(",")
    if k not in daftar_komoditas.value:
        rusak.add(1)
        return []
    if h.strip() in ("", "-"):
        kosong.add(1)
        return []
    return [((k, t[:7]), (float(h), 1))]   # (komoditas, bulan) -> (jumlah, n)


pasang = isi.flatMap(pasangan).cache()     # cache: dipakai dua kali di bawah
n_pasang = pasang.count()                   # action pertama mengisi cache dan accumulator
print("Baris berharga (pasangan):", n_pasang)
print("Accumulator baris kosong  :", kosong.value, "| komoditas tak dikenal:", rusak.value)

t0 = time.time()
rata_reduce = (pasang.reduceByKey(lambda a, b: (a[0] + b[0], a[1] + b[1]))
               .mapValues(lambda v: v[0] / v[1]))
hasil_reduce = dict(rata_reduce.collect())
t_reduce = time.time() - t0

t0 = time.time()
rata_group = (pasang.groupByKey()
              .mapValues(lambda vs: (lambda l: sum(x[0] for x in l) / sum(x[1] for x in l))(list(vs))))
hasil_group = dict(rata_group.collect())
t_group = time.time() - t0

sama = all(abs(hasil_reduce[k] - hasil_group[k]) < 1e-6 for k in hasil_reduce) and hasil_reduce.keys() == hasil_group.keys()
print(f"Rata-rata per (komoditas,bulan): {len(hasil_reduce)} kunci; reduceByKey == groupByKey: {sama}")
print(f"Waktu reduceByKey {t_reduce:.2f}s | groupByKey {t_group:.2f}s (data kecil, selisih tidak bermakna;")
print("  pada data besar reduceByKey menggabungkan di sisi map sehingga shuffle jauh lebih kecil).")
print("Contoh:", sorted(hasil_reduce.items())[:3])
print("Rata-rata 5 bulan termahal:")
for k, v in sorted(hasil_reduce.items(), key=lambda kv: -kv[1])[:5]:
    print(f"  {k[0]:22s} {k[1]}  Rp{v:,.0f}")

# nama komoditas dan jumlah hari berharga (reduceByKey sederhana)
hari = berharga.map(lambda r: (r[1], 1)).reduceByKey(lambda a, b: a + b).sortByKey().collect()
print("Hari berharga per komoditas:", hari)
spark.stop()
