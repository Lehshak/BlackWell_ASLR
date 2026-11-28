#!/usr/bin/env bash
# Run the plain-CUDA probe N times, each in a fresh process.
#   ./run_cuda_probe.sh            # N=1000, CPU ASLR on (normal)
#   N=1000 MODE=aslr_off ./run_cuda_probe.sh   # CPU ASLR disabled via setarch -R
set -euo pipefail
cd "$(dirname "$0")"
N=${N:-1000}
MODE=${MODE:-aslr_on}
make -C cuda_probe >/dev/null
GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1 | tr ' ' '_' | tr -cd '[:alnum:]_-')
OUT="results/cuda/${GPU}/${MODE}"
mkdir -p "$OUT"
# Table 1 settings (GPU / OS / CUDA / Driver)
echo "$(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader), $(. /etc/os-release && echo $PRETTY_NAME), kernel $(uname -r), CUDA $(nvcc --version 2>/dev/null | grep -o "release [0-9.]*" | cut -d" " -f2)" > "$OUT/settings.txt"
PREFIX=""
[ "$MODE" = "aslr_off" ] && PREFIX="setarch $(uname -m) -R"
echo "Running $N probes -> $OUT"
for i in $(seq -w 1 "$N"); do
  $PREFIX ./cuda_probe/aslr_probe > "$OUT/run_$i.json"
  [ $((10#$i % 100)) -eq 0 ] && echo "  $i/$N"
done
echo "Done. Analyse with: python3 entropy.py $OUT"
