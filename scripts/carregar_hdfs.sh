#!/usr/bin/env bash
# Requer HDFS operacional; execute no host Linux com cliente configurado.
set -euo pipefail
origin=${1:?Informe origem}; lote=${2:?Informe lote}
[[ "$origin" =~ ^(sintetico|real_api|real_publico|real_organizacao)$ && "$lote" =~ ^[a-zA-Z0-9_-]+$ ]] || exit 2
localdir="local/lotes/$origin/$lote"
test -s "$localdir/silver/posts.tsv"
fs=$(hdfs getconf -confKey fs.defaultFS)
[[ "$fs" == hdfs://* ]] || { echo 'Nao e HDFS: abortado'; exit 2; }
base="${fs%/}/eixao/$origin/$lote"
hdfs dfs -ls "${fs%/}/" >/dev/null
if hdfs dfs -test -e "$base"; then echo 'Lote ja existe; escolha outro ID'; exit 2; fi
hdfs dfs -mkdir -p "$base/bronze"
hdfs dfs -chmod 700 "$base" "$base/bronze"
hdfs dfs -mkdir "$base/silver"
hdfs dfs -chmod 700 "$base/silver"
hdfs dfs -put "$localdir/bronze/posts.jsonl" "$base/bronze/"
hdfs dfs -put "$localdir/silver/posts.tsv" "$base/silver/"
hdfs dfs -put "$localdir/qualidade.json" "$base/"
hdfs dfs -ls -R "$base"
printf 'Silver: %s/silver\n' "$base"
