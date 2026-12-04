#!/usr/bin/env bash
# Runs all of Part B on a fresh Linux machine (e.g. a lab PC) and writes one summary.
#   git clone https://github.com/Lehshak/BlackWell_ASLR.git && cd BlackWell_ASLR
#   nohup bash run_all.sh > run_all.log 2>&1 &      # keeps running if SSH drops
#   tail -f run_all.log                           # watch progress
# Output: LAB_RESULTS_<gpu>.md with every table. Paste it to Claude.
# Options: N_CUDA=1000 N_VLLM=30 GPU_UTIL=0.6 SKIP_VLLM=1 VENV=/tmp/aslr-venv
set -euo pipefail
cd "$(dirname "$0")"
ROOT=$(pwd)
N_CUDA=${N_CUDA:-1000}
N_VLLM=${N_VLLM:-30}
VENV=${VENV:-$ROOT/.venv}
export PIP_NO_CACHE_DIR=1          # don't fill a small lab home quota
log() { echo "[$(date +%H:%M:%S)] $*"; }

# 0. Checks
command -v nvidia-smi >/dev/null || { echo "nvidia-smi not found: no NVIDIA GPU/driver here"; exit 1; }
nvidia-smi --query-gpu=name,driver_version,memory.used,memory.total --format=csv,noheader
for c in /usr/local/cuda/bin /usr/local/cuda-*/bin; do
  [ -x "$c/nvcc" ] && export PATH="$c:$PATH" && break
done
command -v nvcc >/dev/null || { echo "nvcc not found. Try 'module load cuda' first."; exit 1; }
PY=""
for p in python3.12 python3.11 python3.10 python3; do
  if command -v "$p" >/dev/null && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then PY=$p; break; fi
done
[ -n "$PY" ] || { echo "Need Python 3.10 or newer"; exit 1; }
log "Python: $($PY --version), nvcc: $(nvcc --version | grep -o 'release [0-9.]*')"
log "Free space where the venv goes (vLLM needs ~10 GB):"; df -h "$(dirname "$VENV")" | tail -1

# 1. Python environment
[ -d "$VENV" ] || "$PY" -m venv "$VENV"
source "$VENV/bin/activate"
pip install -q -r requirements.txt

GPU=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1 | tr ' ' '_' | tr -cd '[:alnum:]_-')
cd partB_layout

# 2. Plain CUDA probe, CPU ASLR on and off
rm -rf "results/cuda/$GPU"
log "CUDA probe x$N_CUDA, ASLR on";  N=$N_CUDA ./run_cuda_probe.sh
log "CUDA probe x$N_CUDA, ASLR off"; N=$N_CUDA MODE=aslr_off ./run_cuda_probe.sh

# 3. vLLM
if [ "${SKIP_VLLM:-0}" != 1 ]; then
  log "Installing vLLM (several minutes)"; pip install -q vllm
  INC=$(python -c "import sysconfig; print(sysconfig.get_paths()['include'])")
  if [ ! -f "$INC/Python.h" ]; then
    export EAGER=1
    log "Python.h missing (no python3-dev): running vLLM with enforce_eager"
  fi
  rm -rf "results/vllm/$GPU"
  log "vLLM x$N_VLLM"
  N=$N_VLLM ./run_vllm_probe.sh || log "vLLM failed - see results/vllm/$GPU/aslr_on/log_*.txt"
fi

# 4. One summary file with every table
OUT="$ROOT/LAB_RESULTS_${GPU}.md"
{
  echo "# Results on $(hostname): $GPU"
  echo "OS: $(. /etc/os-release && echo "$PRETTY_NAME"), kernel $(uname -r), randomize_va_space=$(cat /proc/sys/kernel/randomize_va_space)"
  echo "vLLM: $(python -c 'import vllm; print(vllm.__version__)' 2>/dev/null || echo n/a), eager=${EAGER:-0}"
  for d in "results/cuda/$GPU/aslr_on" "results/cuda/$GPU/aslr_off" "results/vllm/$GPU/aslr_on"; do
    if ls "$d"/run_*.json >/dev/null 2>&1; then
      python entropy.py "$d" >/dev/null
      echo; echo "## $d"; cat "$d/table3.md"
    fi
  done
} > "$OUT"
cat "$OUT"
log "Done. Paste $OUT to Claude, or: git add . && git commit -m 'Lab results' && git push"
