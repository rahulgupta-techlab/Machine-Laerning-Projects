"""One row per patient, then KPIs and comparisons between groups."""
import numpy as np
import pandas as pd

from .load import FLAGS, RELEASES, START

TRIAGE = "ER Sepsis Triage"
# Time targets used in Mannhardt & Blinde (2017), counted from the sepsis triage.
TARGETS = {"IV Antibiotics": 60, "LacticAcid": 180}


def case_table(log):
    first = log.groupby(["case_id", "activity"])["timestamp"].min().unstack()
    for col in [START, TRIAGE, "Return ER", "Admission IC", *TARGETS, *RELEASES]:
        if col not in first:
            first[col] = pd.NaT
    t = pd.DataFrame(index=first.index)
    t["triage"] = first[TRIAGE]
    for act in TARGETS:
        t[f"min_to_{act}"] = (first[act] - first[TRIAGE]).dt.total_seconds() / 60
    release = first[RELEASES].min(axis=1)
    t["released"] = release.notna()
    t["stay_days"] = (release - first[START]).dt.total_seconds() / 86400
    back = (first["Return ER"] - release).dt.total_seconds() / 86400
    t["return_28d"] = back.between(0, 28)
    t["intensive_care"] = first["Admission IC"].notna()
    reg = log[log["activity"] == START].drop_duplicates("case_id").set_index("case_id")
    for col in ["age", *FLAGS]:
        if col in reg:
            t[col] = reg[col]
    return t


def target_check(cases):
    """Three outcomes per target. A patient without the step is NOT counted as late,
    because the log does not say if the step was needed."""
    out = {}
    for act, limit in TARGETS.items():
        m = cases.loc[cases["triage"].notna(), f"min_to_{act}"]
        done = m.dropna()
        out[act] = {
            "limit_min": limit,
            "patients_with_triage": int(len(m)),
            "step_recorded": int(len(done)),
            "in_time": int((done <= limit).sum()),
            "in_time_pct": round(100 * float((done <= limit).mean()), 1) if len(done) else None,
            "before_triage": int((done < 0).sum()),
            "median_min": round(float(done.median()), 1) if len(done) else None,
        }
    return out


def bootstrap_diff(a, b, runs=2000, seed=7):
    """95 % interval for the difference of two medians."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = [np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))) for _ in range(runs)]
    return [round(float(x), 1) for x in np.percentile(d, [2.5, 97.5])]


def compare_groups(cases, flag, value="min_to_IV Antibiotics"):
    d = cases[[flag, value]].dropna()
    yes = d.loc[d[flag].astype(bool), value]
    no = d.loc[~d[flag].astype(bool), value]
    return {"flag": flag, "n_yes": len(yes), "n_no": len(no),
            "median_yes": round(float(yes.median()), 1), "median_no": round(float(no.median()), 1),
            "diff_95ci": bootstrap_diff(yes, no)}


def variants(log):
    return log.groupby("case_id")["activity"].agg(tuple).value_counts()


def summary(log):
    c = case_table(log)
    v = variants(log)
    rel = c[c["released"]]
    return {
        "targets": target_check(c),
        "groups": [compare_groups(c, f) for f in FLAGS],
        "median_stay_days": round(float(rel["stay_days"].median()), 1),
        "return_28d": int(rel["return_28d"].sum()),
        "return_28d_pct": round(100 * float(rel["return_28d"].mean()), 1),
        "intensive_care": int(c["intensive_care"].sum()),
        "variants": int(len(v)),
        "cases_with_unique_variant": int((v == 1).sum()),
    }
