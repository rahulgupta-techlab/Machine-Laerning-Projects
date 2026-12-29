"""python scripts/run.py data/sepsis.rda  ->  results/summary.json and results/antibiotics.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathway.kpis import case_table, summary
from pathway.load import load, quality_report

log = load(sys.argv[1])
res = {"quality": quality_report(log), **summary(log)}
Path("results").mkdir(exist_ok=True)
Path("results/summary.json").write_text(json.dumps(res, indent=2) + "\n")
print(json.dumps(res, indent=2))

m = case_table(log)["min_to_IV Antibiotics"].dropna()
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.hist(m.clip(-60, 480), bins=range(-60, 490, 15), color="#2a78d6")
ax.axvline(60, color="#333", lw=1.2)
ax.text(66, ax.get_ylim()[1] * 0.92, "1 hour target")
ax.set_xlabel("Minutes from sepsis triage to first antibiotics (last bar: 480 or more)")
ax.set_ylabel("Patients")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("results/antibiotics.png", dpi=150)
