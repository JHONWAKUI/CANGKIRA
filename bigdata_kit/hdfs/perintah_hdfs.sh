#!/usr/bin/env bash
# Praktikum minggu 2: perintah dasar HDFS. Jalankan di dalam container namenode:
#   docker compose exec namenode bash /hdfs/perintah_hdfs.sh
# (atau salin-tempel per baris). Pada instalasi Hadoop biasa, ubah /data ke folder data_bigdata.
set -x
HDFS_DIR=/user/cangkira

hdfs dfs -mkdir -p $HDFS_DIR/input                      # mkdir: buat direktori
hdfs dfs -ls /user                                      # ls   : daftar isi
hdfs dfs -put -f /data/harga_long.csv $HDFS_DIR/input/  # put  : unggah dari lokal ke HDFS
hdfs dfs -put -f /data/cuaca_harian.csv $HDFS_DIR/input/
hdfs dfs -put -f /data/kata.txt $HDFS_DIR/input/
hdfs dfs -ls -h $HDFS_DIR/input                         # ls -h: ukuran terbaca manusia
hdfs dfs -cat $HDFS_DIR/input/harga_long.csv | head -5  # cat  : lihat isi file
hdfs dfs -du -h $HDFS_DIR/input                         # du   : pemakaian ruang
hdfs dfs -get $HDFS_DIR/input/kata.txt /tmp/kata_salinan.txt   # get: unduh ke lokal
hdfs fsck $HDFS_DIR/input/harga_long.csv -files -blocks # lihat blok dan DataNode penyimpan
hdfs dfs -rm $HDFS_DIR/input/kata.txt                   # rm   : hapus file
hdfs dfs -rm -r -f $HDFS_DIR/tmp                        # rm -r: hapus direktori
hdfs dfsadmin -report | head -20                        # status cluster
# Web UI NameNode: http://localhost:9870  -> menu Utilities > Browse the file system -> /user/cangkira/input
