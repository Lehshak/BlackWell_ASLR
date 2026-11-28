#!/usr/bin/env python3
"""Part A step 1: download every vLLM security advisory from GitHub.

Writes data/cves_autolabeled.csv, with bug_class guessed from the CWE.
Then: cp data/cves_autolabeled.csv data/cves_labeled.csv and fix labels by hand.
Optional: export GITHUB_TOKEN=... if you hit the rate limit.
"""
import csv, json, os, re, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / "data" / "cves_autolabeled.csv"

CWE_CLASS = {
    "CWE-502": "deserialization", "CWE-918": "ssrf",
    "CWE-400": "dos", "CWE-770": "dos", "CWE-789": "dos", "CWE-1333": "dos", "CWE-674": "dos",
    "CWE-119": "memory_safety", "CWE-125": "memory_safety", "CWE-129": "memory_safety",
    "CWE-787": "memory_safety", "CWE-190": "memory_safety", "CWE-416": "memory_safety",
    "CWE-94": "code_injection", "CWE-77": "code_injection", "CWE-78": "code_injection",
    "CWE-22": "path_traversal", "CWE-287": "auth", "CWE-306": "auth", "CWE-862": "auth",
    "CWE-208": "side_channel", "CWE-203": "side_channel",
}


def fetch_all():
    url = "https://api.github.com/advisories?ecosystem=pip&affects=vllm&per_page=100"
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    items = []
    while url:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as r:
            items += json.load(r)
            m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link", ""))
            url = m.group(1) if m else None
    return items


def main():
    rows = []
    for a in fetch_all():
        cwes = [c["cwe_id"] for c in a.get("cwes", [])]
        classes = [CWE_CLASS[c] for c in cwes if c in CWE_CLASS]
        bug = "memory_safety" if "memory_safety" in classes else (classes[0] if classes else "other")
        guess = "check" if bug == "memory_safety" else "no"
        rows.append({
            "ghsa_id": a["ghsa_id"], "cve_id": a.get("cve_id") or "",
            "published": (a.get("published_at") or "")[:10],
            "severity": a.get("severity") or "", "cwes": " ".join(cwes),
            "summary": a.get("summary") or "", "url": a.get("html_url") or "",
            # labelling columns -- see LABELING_GUIDE.md
            "bug_class": bug, "location": "", "attacker_controls": "",
            "needs_absolute_address": guess, "aslr_relevant": guess,
            "reviewed": "n", "notes": "",
        })
    rows.sort(key=lambda r: r["published"])
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} advisories -> {OUT}")


if __name__ == "__main__":
    main()
