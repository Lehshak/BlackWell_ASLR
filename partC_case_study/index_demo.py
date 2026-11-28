#!/usr/bin/env python3
"""Part C: why an out-of-bounds *index* (CVE-2026-93989) ignores ASLR.

vLLM stores logits for a batch as one flat buffer: row r = one request,
V = vocab size. Writing logits[r][t] touches flat position r*V + t.
If t >= V (no bounds check), the write lands in another request's row.
The target depends only on r, t and V -- never on the buffer's address --
so randomising where the buffer starts (ASLR) changes nothing.
"""
V, B = 151_936, 4  # Qwen2.5 vocab size, 4 requests in the batch

print(f"vocab V={V}, batch={B}, buffer = {B * V} elements\n")
print("attacker row | bad token id | flat index | lands in row | column")
for row, tok in [(0, 100), (0, V + 5), (0, 2 * V + 7), (1, V - 1), (3, V + 1)]:
    flat = row * V + tok
    hit = flat // V
    where = str(hit) if hit < B else "PAST END of buffer"
    print(f"{row:12} | {tok:12} | {flat:10} | {where:>12} | {flat % V}")

print("\nSame result for every possible buffer address -> 0 bits of ASLR protection.")
print("Part B's 'logits' rel_bits shows whether even the PAST END target is fixed.")
