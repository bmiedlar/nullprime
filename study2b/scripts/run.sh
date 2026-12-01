#!/usr/bin/env bash
# Usage: run.sh <items.csv> <log-dir> <limit-dollars> [model ...]   Every cell per model; skips finished cells; stops at the limit.
cd "$(dirname "$0")/../.."
items=$1; logs=$2; limit=$3; shift 3
models=("$@")
mkdir -p "$logs"
for model in "${models[@]}"; do
  for cell in ${CELLS:-W-cut W-room D-cut D-room E-cut E-room S-cut S-room}; do
    source=${cell%-*}; timing=${cell#*-}
    if PYTHONPATH=src .venv/Scripts/python.exe runs/study2b/spend.py "$logs" | grep -qE "^$model +$cell success"; then continue; fi
    spent=$(PYTHONPATH=src .venv/Scripts/python.exe runs/study2b/spend.py "$logs" | tail -1 | sed 's/TOTAL \$//')
    if .venv/Scripts/python.exe -c "import sys; sys.exit(0 if $spent >= $limit else 1)"; then echo "STOP: spent \$$spent, limit \$$limit"; exit 0; fi
    echo "$(date +%H:%M) $model $cell"
    PYTHONPATH=src .venv/Scripts/python.exe runs/study2b/eval2b.py $source $timing "$items" "$model" "$logs" 2>&1 | tail -3
  done
done
PYTHONPATH=src .venv/Scripts/python.exe runs/study2b/spend.py "$logs"
