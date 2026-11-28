#!/usr/bin/env python3
"""Part B analysis, using the metrics of the S&P 2026 GPU ASLR paper.

    python3 entropy.py results/cuda/<gpu>/aslr_on [more dirs ...]

  Habs  = number of address bits that ever change across runs (paper Sec 5.1)
  Hcorr = Habs of (address - anchor); anchor = first object in the run files.
          0 means: once the anchor leaks, this object's address is known exactly.

Per dir writes table3.md (paper's Table 3 format, with the paper's Ada numbers
beside ours) and prints it. Names like "weights:<x>" are merged into one row.
"""
import csv, json, sys
from pathlib import Path

PRIOR = {r["object"]: r for r in csv.DictReader(open(Path(__file__).parent / "prior_work.csv"))}


def changed_bits(vals):
    mask = 0
    for v in vals:
        mask |= v ^ vals[0]
    return [i for i in range(64) if mask >> i & 1]


def bit_range(bits):
    return f"[{bits[0]}, {bits[-1]}]" if bits else "None"


def analyse(d):
    runs = [json.load(open(p))["addrs"] for p in sorted(Path(d).glob("run_*.json"))]
    names = [k for k in runs[0] if all(k in r for r in runs)]
    anchor = names[0]
    groups = {}  # row name -> (set of changed bits, max Hcorr, count)
    for k in names:
        vals = [r[k] for r in runs]
        rel = [(r[k] - r[anchor]) & (2**64 - 1) for r in runs]
        row = k.split(":")[0]
        bits, hc, n = groups.get(row, (set(), 0, 0))
        groups[row] = (bits | set(changed_bits(vals)), max(hc, len(changed_bits(rel))), n + 1)

    settings = Path(d) / "settings.txt"
    lines = [f"Setup: {settings.read_text().strip() if settings.exists() else '?'}",
             f"Runs: {len(runs)}   Anchor for Hcorr: {anchor}", "",
             "| Memory object | Habs | Changed Bits | Hcorr | Paper Habs (4090 laptop, Ada) |",
             "|---|---|---|---|---|"]
    for row, (bits, hc, n) in groups.items():
        bits = sorted(bits)
        label = f"{row} ({n} tensors)" if n > 1 else row
        p = PRIOR.get(row)
        paper = f"{p['habs']} {p['changed_bits']}" if p else "not measured"
        lines.append(f"| {label} | {len(bits)} | {bit_range(bits)} | {hc} | {paper} |")
    fixed = sum(hc == 0 for _, hc, _ in groups.values())
    lines.append(f"\nOne leaked {anchor} pointer reveals {fixed}/{len(groups)} rows exactly (Hcorr = 0).")
    text = "\n".join(lines)
    (Path(d) / "table3.md").write_text(text + "\n")
    print(f"\n== {d}\n{text}")


for d in sys.argv[1:]:
    analyse(d)
