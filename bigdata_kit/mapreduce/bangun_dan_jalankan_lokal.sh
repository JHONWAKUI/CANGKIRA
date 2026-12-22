#!/usr/bin/env bash
# Kompilasi, buat JAR, dan jalankan job MapReduce dalam mode lokal (LocalJobRunner)
# tanpa cluster Hadoop. Memakai jar Hadoop yang ikut paket pyspark (pip install pyspark==3.5.3).
# Pakai: bash bangun_dan_jalankan_lokal.sh   (dari folder mapreduce/)
set -euo pipefail
cd "$(dirname "$0")"
JARS="${PYSPARK_JARS:-$(python3 -c 'import pyspark,os;print(os.path.join(os.path.dirname(pyspark.__file__),"jars"))')}"
CP="$JARS/hadoop-client-api-3.3.4.jar:$JARS/hadoop-client-runtime-3.3.4.jar:$JARS/slf4j-api-2.0.7.jar:$JARS/log4j-slf4j2-impl-2.20.0.jar:$JARS/log4j-api-2.20.0.jar:$JARS/log4j-core-2.20.0.jar:$JARS/commons-logging-1.1.3.jar"
DATA=../data_bigdata

echo "== 1. Kompilasi =="
rm -rf kelas && mkdir kelas
javac --release 11 -cp "$CP" -d kelas WordCount.java AvgHargaBulanan.java

echo "== 2. Kemas JAR =="
jar cf cangkira-mr.jar -C kelas .
ls -l cangkira-mr.jar

echo "== 3. Jalankan WordCount =="
rm -rf contoh_output_wordcount
java -Dlog4j2.configurationFile=log4j2.properties -cp "cangkira-mr.jar:$CP" WordCount "$DATA/kata.txt" contoh_output_wordcount 2>&1 | grep -v "^Picked up" | tee contoh_log.txt | tail -5

echo "== 4. Jalankan AvgHargaBulanan =="
rm -rf contoh_output
java -Dlog4j2.configurationFile=log4j2.properties -cp "cangkira-mr.jar:$CP" AvgHargaBulanan "$DATA/harga_long.csv" contoh_output 2>&1 | grep -v "^Picked up" | tee -a contoh_log.txt | tail -5

echo "== Selesai. Hasil: contoh_output/part-r-00000, log: contoh_log.txt =="
# Di cluster sungguhan (HDFS + YARN) perintahnya:
#   hadoop jar cangkira-mr.jar AvgHargaBulanan /user/cangkira/input/harga_long.csv /user/cangkira/output
