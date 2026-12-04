# GPU ASLR on Blackwell — does ASLR protect vLLM?

CSC498 project (Lehshak Teelockchand). Three parts:

| Part | Question | Runs on |
|---|---|---|
| **A** CVE study | Of all vLLM security advisories, how many would ASLR even help with? | any machine |
| **B** Layout measurement | How random are GPU addresses on Blackwell, for a plain CUDA program vs vLLM? What's left once one pointer leaks? | GPU PC (Linux / WSL2) |
| **C** Case study | Walk one real bug (CVE-2026-93989, OOB index into logits) through Part B's data | any machine |

## Part A — CVE study
```bash
cd partA_cves
python3 fetch_advisories.py                       # -> data/cves_autolabeled.csv
cp data/cves_autolabeled.csv data/cves_labeled.csv  # then label by hand (LABELING_GUIDE.md)
python3 analyze_cves.py                           # -> data/cve_summary.md, figures/
```

## Part B — layout measurement (GPU PC)
```bash
cd partB_layout
./run_cuda_probe.sh                    # plain CUDA, 1000 runs
MODE=aslr_off ./run_cuda_probe.sh      # same with CPU ASLR disabled
pip install vllm
./run_vllm_probe.sh                    # vLLM, 30 runs (MODEL=... to change model)
python3 entropy.py results/cuda/*/* results/vllm/*/*
```
Metrics and tables follow "Demystifying and Exploiting ASLR on NVIDIA GPUs" (S&P 2026):
- **Habs**: address bits that change across runs (ASLR entropy), plus the changed-bit range.
- **Hcorr**: Habs of (address - one leaked pointer). 0 = fully predictable after one leak.
- `entropy.py` writes `table3.md` per dataset in the paper's Table 3 format, with the paper's
  Ada (RTX 4090 laptop) numbers from `prior_work.csv` in the last column.
- `settings.txt` in each results folder = our row for the paper's Table 1 (GPU / OS / CUDA / driver).
- GPU global stack, system constant mem, func & string table and GPU library are not measured:
  the paper needed GPU memory dumps for those. The paper shows they share .text's offset (Hcorr = 0).
- GPU .text is not measured either: a device function pointer is an offset inside the code
  segment (prints e.g. 496), not an address. The leaked pointer for Hcorr is GPU constant
  memory, which the paper found moves with .text (20 bits, [25, 44]).
- Optional: rerun `run_cuda_probe.sh` on a lab RTX 4080 (Ada) for our own previous-gen point.

## Everything in one go (e.g. a lab PC with native Linux)
```bash
git clone https://github.com/Lehshak/BlackWell_ASLR.git && cd BlackWell_ASLR
nohup bash run_all.sh > run_all.log 2>&1 &     # keeps running if SSH drops
tail -f run_all.log                          # watch progress (Ctrl+C stops watching only)
```
Runs the CUDA probe (ASLR on/off) and vLLM, then writes `LAB_RESULTS_<gpu>.md` with all tables.
Options: `N_CUDA=1000 N_VLLM=30 GPU_UTIL=0.6 SKIP_VLLM=1 VENV=/tmp/aslr-venv`.

## Part C — case study
```bash
python3 partC_case_study/index_demo.py
```

## Report numbers checklist
1. # vLLM advisories, by bug class and year (A)
2. % where ASLR is relevant (A) ← headline
3. Blackwell Table 3 (Habs per object, CPU ASLR on/off) next to the paper's Ada numbers (B)
4. vLLM Habs vs Hcorr for weights / KV cache / logits (B)
5. "One leaked pointer reveals X of Y regions" (B)
6. Logits offset stability + index demo (C)
