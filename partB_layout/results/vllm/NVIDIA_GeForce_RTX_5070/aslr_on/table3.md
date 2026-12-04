Setup: NVIDIA GeForce RTX 5070, 610.88, Ubuntu 24.04.5 LTS, kernel 6.18.58.1-microsoft-standard-WSL2, CUDA 13.3
Runs: 30   Anchor for Hcorr: weights:model.embed_tokens.weight

| Memory object | Habs | Changed Bits | Hcorr | Paper Habs (4090 laptop, Ada) |
|---|---|---|---|---|
| weights (170 tensors) | 0 | None | 0 | not measured |
| KV cache (24 tensors) | 0 | None | 0 | not measured |
| logits | 0 | None | 0 | not measured |

One leaked weights:model.embed_tokens.weight pointer reveals 3/3 rows exactly (Hcorr = 0).
