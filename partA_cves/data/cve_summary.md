```
Advisories: 89 unique (7 duplicates removed), 2024-09-17 to 2026-10-28
ASLR relevant (exploit needs a real address): 4/89 = 4.5%

By bug class:
                 count  aslr_relevant
bug_class                            
dos                 40              0
deserialization     10              0
logic               10              0
code_injection       8              0
info_leak            8              0
memory_safety        8              4
ssrf                 5              0

By location:
location
python_cpu     66
network_dep    11
gpu_memory      7
native_cpu      5

By year:
published
2024     2
2025    30
2026    57

ASLR-relevant rows:
        cve_id             ghsa_id                                                          notes
CVE-2025-62164 GHSA-mrw7-hf4f-83pf         CVE-2025-62164: sparse tensor OOB write, potential RCE
CVE-2026-56340 GHSA-mcmc-2m55-j8jj                               follow-up fix for CVE-2025-62164
CVE-2026-22778 GHSA-4r2x-xpjr-7cvv CVE-2026-22778: heap overflow in video decoding + address leak
CVE-2026-73557 GHSA-pr7f-p5mw-fc87                                   bypass of CVE-2025-62164 fix
```
