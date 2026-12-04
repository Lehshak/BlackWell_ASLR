Setup: NVIDIA GeForce RTX 5070, 610.88, Ubuntu 24.04.5 LTS, kernel 6.18.58.1-microsoft-standard-WSL2, CUDA 13.3
Runs: 1000   Anchor for Hcorr: GPU user-declared constant

| Memory object | Habs | Changed Bits | Hcorr | Paper Habs (4090 laptop, Ada) |
|---|---|---|---|---|
| GPU user-declared constant | 0 | None | 0 | 20 [25, 44] |
| GPU local stack | 0 | None | 0 | 19 [26, 44] |
| GPU heap | 0 | None | 0 | 0 None |
| GPU cudaMalloc 256B | 0 | None | 0 | not measured |
| GPU cudaMalloc 2MB | 0 | None | 0 | not measured |
| GPU cudaMalloc 1GB | 0 | None | 0 | not measured |
| CPU env variables | 0 | None | 0 | 22 [12, 33] |
| CPU stack | 0 | None | 0 | 30 [4, 33] |
| CPU global variables | 0 | None | 0 | 34 [12, 45] |
| CPU shared memory | 0 | None | 0 | 33 [12, 44] |
| CPU heap (16B size) | 0 | None | 0 | 41 4, [6, 45] |
| CPU CUDA library | 0 | None | 0 | 34 [12, 45] |
| CPU glibc (system) | 0 | None | 0 | 24 [21, 44] |
| CPU .text (main) | 0 | None | 0 | 34 [12, 45] |

One leaked GPU user-declared constant pointer reveals 14/14 rows exactly (Hcorr = 0).
