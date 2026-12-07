#!/usr/bin/env bash
uname -srm
if [ -f /etc/os-release ]; then cat /etc/os-release; else sw_vers; fi
if command -v free >/dev/null; then free -h; else sysctl -n hw.memsize; fi
getconf _NPROCESSORS_ONLN
df -h .
for cmd in python3 git java hadoop hdfs hive beeline docker; do
 if command -v "$cmd" >/dev/null; then
  echo "$cmd: localizado"
  case "$cmd" in java) java -version;; hadoop|hdfs) "$cmd" version;; *) "$cmd" --version;; esac
 else echo "$cmd: nao localizado"; fi
done
if command -v docker >/dev/null; then docker compose version; docker version; docker ps -a --format 'table {{.Image}}\t{{.Status}}'; fi
