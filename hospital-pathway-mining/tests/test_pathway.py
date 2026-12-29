import pandas as pd

from pathway.kpis import case_table, target_check, variants
from pathway.load import clean, quality_report


def make(rows):
    d = pd.DataFrame(rows, columns=["case_id", "activity", "timestamp"])
    d[".order"] = range(len(d))
    return clean(d)


T = "2014-01-01 "


def test_patient_with_id_na_is_kept():
    log = make([(None, "ER Registration", T + "10:00"), ("B", "ER Registration", T + "10:00")])
    assert quality_report(log)["cases"] == 2


def test_in_time_late_and_missing_are_separate():
    log = make([
        ("A", "ER Sepsis Triage", T + "10:00"), ("A", "IV Antibiotics", T + "10:59"),
        ("B", "ER Sepsis Triage", T + "10:00"), ("B", "IV Antibiotics", T + "11:01"),
        ("C", "ER Sepsis Triage", T + "10:00"),
    ])
    r = target_check(case_table(log))["IV Antibiotics"]
    assert (r["patients_with_triage"], r["step_recorded"], r["in_time"]) == (3, 2, 1)


def test_first_dose_counts():
    log = make([("A", "ER Sepsis Triage", T + "10:00"), ("A", "IV Antibiotics", T + "12:00"),
                ("A", "IV Antibiotics", T + "10:30")])
    assert case_table(log).loc["A", "min_to_IV Antibiotics"] == 30


def test_return_after_28_days_is_not_counted():
    log = make([
        ("A", "ER Registration", T + "10:00"), ("A", "Release A", "2014-01-05 00:00"), ("A", "Return ER", "2014-01-20 00:00"),
        ("B", "ER Registration", T + "10:00"), ("B", "Release A", "2014-01-05 00:00"), ("B", "Return ER", "2014-03-20 00:00"),
    ])
    assert case_table(log)["return_28d"].tolist() == [True, False]


def test_same_timestamp_keeps_original_order():
    log = make([("A", "CRP", T + "10:00"), ("A", "Leucocytes", T + "10:00")])
    assert variants(log).index[0] == ("CRP", "Leucocytes")
