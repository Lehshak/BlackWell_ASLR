#!/usr/bin/env bash
# Start vLLM N times (fresh process each time) and save its layout.
#   ./run_vllm_probe.sh                 # N=30, CPU ASLR on
#   MODE=aslr_off ./run_vllm_probe.sh   # CPU ASLR disabled via setarch -R
set -euo pipefail
cd "$(dirname "$0")"
N=${N:-30}
MODE=${MODE:-aslr_on}
GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1 | tr ' ' '_' | tr -cd '[:alnum:]_-')
OUT="results/vllm/${GPU}/${MODE}"
mkdir -p "$OUT"
# Table 1 settings (GPU / OS / CUDA / Driver)
echo "$(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader), $(. /etc/os-release && echo $PRETTY_NAME), kernel $(uname -r), CUDA $(nvcc --version 2>/dev/null | grep -o "release [0-9.]*" | cut -d" " -f2)" > "$OUT/settings.txt"
PREFIX=""
[ "$MODE" = "aslr_off" ] && PREFIX="setarch $(uname -m) -R"
for i in $(seq -w 1 "$N"); do
  echo "run $i/$N"
  $PREFIX python3 vllm_probe.py "$OUT/run_$i.json" > "$OUT/log_$i.txt" 2>&1 || { echo "failed, see $OUT/log_$i.txt"; exit 1; }
done
echo "Done. Analyse with: python3 entropy.py $OUT"
