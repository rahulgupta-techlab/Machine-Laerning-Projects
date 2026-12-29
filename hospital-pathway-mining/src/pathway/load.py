"""Load the event log and check it before any analysis."""
import pandas as pd

START = "ER Registration"
RELEASES = [f"Release {x}" for x in "ABCDE"]
# Organ dysfunction, low blood pressure, low oxygen (field names are Dutch).
FLAGS = ["disfuncorg", "hypotensie", "hypoxie"]


def load(path):
    """Read the .rda file from the R package eventdataR."""
    import pyreadr

    return clean(next(iter(pyreadr.read_r(path).values())))


def clean(raw):
    log = raw.copy()
    # One patient has the ID "NA". R and pandas both read it as a missing value,
    # so this patient would silently disappear from every groupby.
    log["case_id"] = log["case_id"].astype(object).where(log["case_id"].notna(), "NA").astype(str)
    log["activity"] = log["activity"].astype(str)
    log["timestamp"] = pd.to_datetime(log["timestamp"])
    for col in ("lacticacid", "leucocytes"):
        if col in log:
            log[col] = pd.to_numeric(log[col], errors="coerce")
    return log.sort_values(["case_id", "timestamp", ".order"], kind="stable").reset_index(drop=True)


def quality_report(log):
    """Count problems that would change the results. Nothing is removed here."""
    first = log.groupby("case_id")["activity"].first()
    acts = log.groupby("case_id")["activity"].agg(set)
    return {
        "cases": int(log["case_id"].nunique()),
        "events": int(len(log)),
        "missing_timestamps": int(log["timestamp"].isna().sum()),
        "exact_duplicates": int(log.duplicated(["case_id", "activity", "timestamp"]).sum()),
        "cases_not_starting_with_registration": int((first != START).sum()),
        "cases_without_release": int((~acts.map(lambda s: bool(s & set(RELEASES)))).sum()),
    }
