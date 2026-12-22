#!/usr/bin/env bash
# Praktikum minggu 12: membuat topic dan mencoba producer/consumer CLI (di dalam container kafka).
#   docker compose --profile kafka up -d
#   docker compose exec kafka bash /dev/stdin < streaming/buat_topic.sh
set -x
kafka-topics --bootstrap-server kafka:29092 --create --topic harga --partitions 3 --replication-factor 1 --if-not-exists
kafka-topics --bootstrap-server kafka:29092 --describe --topic harga
echo '{"tanggal":"2026-10-30","komoditas":"Cabai_Rawit_Merah","harga_rp":63750}' | \
  kafka-console-producer --bootstrap-server kafka:29092 --topic harga
kafka-console-consumer --bootstrap-server kafka:29092 --topic harga --from-beginning --max-messages 1
