#!/usr/bin/env bash
# Praktikum minggu 3-4: menjalankan job MapReduce di cluster (HDFS + YARN) dalam container namenode.
# Prasyarat: JAR sudah dibuat (bash mapreduce/bangun_dan_jalankan_lokal.sh) dan perintah_hdfs.sh sudah dijalankan.
set -x
hadoop jar /mr/cangkira-mr.jar WordCount /user/cangkira/input/kata.txt /user/cangkira/out_wordcount
hadoop jar /mr/cangkira-mr.jar AvgHargaBulanan /user/cangkira/input/harga_long.csv /user/cangkira/out_avg
hdfs dfs -cat /user/cangkira/out_avg/part-r-00000 | head
# Log job: YARN UI http://localhost:8088 ; ambil log:  yarn logs -applicationId <id aplikasi>
