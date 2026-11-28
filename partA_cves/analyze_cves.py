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
n = len(df)
aslr = (df["aslr_relevant"].str.lower() == "yes").sum()

out = [f"Advisories: {n}  (reviewed: {(df['reviewed'] == 'y').sum()})",
       f"ASLR relevant: {aslr}/{n} = {100 * aslr / n:.0f}%", "",
       "By bug class:", df["bug_class"].value_counts().to_string(), "",
       "By year:", df["published"].str[:4].value_counts().sort_index().to_string(), "",
       "By location:", df["location"].replace("", "?").value_counts().to_string()]
text = "\n".join(out)
print(text)
(HERE / "data" / "cve_summary.md").write_text("```\n" + text + "\n```\n")

(HERE / "figures").mkdir(exist_ok=True)
fig, ax = plt.subplots(figsize=(6, 3))
df["bug_class"].value_counts().sort_values().plot.barh(ax=ax, color="#4C72B0")
ax.set_xlabel("vLLM advisories")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(HERE / "figures" / "cves_by_class.png", dpi=200)
