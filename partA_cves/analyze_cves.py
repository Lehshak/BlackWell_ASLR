#!/usr/bin/env python3
"""Part A step 2: count the labelled CVEs -> data/cve_summary.md + figures/."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
path = HERE / "data" / "cves_labeled.csv"
if not path.exists():
    path = HERE / "data" / "cves_autolabeled.csv"
    print("WARNING: using unreviewed auto labels\n")
df = pd.read_csv(path, dtype=str).fillna("")
dups = df["notes"].str.contains("duplicate")
df = df[~dups]                      # GitHub re-publishes some advisories as "Duplicate"
n = len(df)
aslr = (df["aslr_relevant"].str.lower() == "yes").sum()
table = df.groupby("bug_class").agg(count=("ghsa_id", "size"),
                                    aslr_relevant=("aslr_relevant", lambda s: (s == "yes").sum()))
table = table.sort_values("count", ascending=False)

out = [f"Advisories: {n} unique ({dups.sum()} duplicates removed), "
       f"{df['published'].min()} to {df['published'].max()}",
       f"ASLR relevant (exploit needs a real address): {aslr}/{n} = {100 * aslr / n:.1f}%", "",
       "By bug class:", table.to_string(), "",
       "By location:", df["location"].value_counts().to_string(), "",
       "By year:", df["published"].str[:4].value_counts().sort_index().to_string(), "",
       "ASLR-relevant rows:", df[df["aslr_relevant"] == "yes"][["cve_id", "ghsa_id", "notes"]].to_string(index=False)]
text = "\n".join(out)
print(text)
(HERE / "data" / "cve_summary.md").write_text("```\n" + text + "\n```\n")

(HERE / "figures").mkdir(exist_ok=True)
fig, ax = plt.subplots(figsize=(6, 3))
names = {"dos": "Denial of service", "deserialization": "Unsafe deserialization",
         "code_injection": "Untrusted code loading", "logic": "Logic / auth",
         "info_leak": "Info leak / side channel", "memory_safety": "Memory safety", "ssrf": "SSRF"}
t = table.iloc[::-1]
labels = [names.get(k, k) for k in t.index]
ax.barh(labels, t["count"] - t["aslr_relevant"], color="#9DB4D3", label="ASLR irrelevant")
ax.barh(labels, t["aslr_relevant"], left=t["count"] - t["aslr_relevant"], color="#C44E52", label="ASLR relevant")
ax.set_xlabel("vLLM advisories")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(HERE / "figures" / "cves_by_class.png", dpi=200)
