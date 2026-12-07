"""Parsing and ranking rules for the ER scorecard.

These functions hold the logic that er_analysis.py uses. They sit in their own
file so the tests can import them without running the whole analysis.
"""
from pathlib import Path

import pandas as pd


def parse_trend_file(path: Path, site_names: dict) -> pd.DataFrame:
    """Read one Ontario Health trend export. Return one row per month and location."""
    hospital, measure, metric = path.stem.split("_")  # e.g. CreditValley_LOSadmitted_avg
    raw = pd.read_csv(path, skiprows=4, dtype=str)  # skip title, label, blank, hospital name
    raw = raw[raw.iloc[:, 0].str.match(r"^20\d{4}$", na=False)]  # keep only month rows
    raw.columns = ["Month", "Ontario", "Site"]
    rows = []
    for col, loc in (("Ontario", "Ontario"), ("Site", site_names[hospital])):
        part = raw[["Month", col]].rename(columns={col: "Value"})
        part["Location"], part["Measure"], part["Metric"] = loc, measure, metric
        rows.append(part)
    return pd.concat(rows, ignore_index=True)


def tidy_trends(paths: list, site_names: dict) -> pd.DataFrame:
    """Combine trend exports into one table, the same shape as the Power BI model."""
    df = pd.concat([parse_trend_file(p, site_names) for p in paths], ignore_index=True)
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")  # "NV" / "NDA" become blank
    df["Date"] = pd.to_datetime(df["Month"] + "01", format="%Y%m%d")
    df = df.drop(columns="Month").drop_duplicates()  # Ontario appears once per file
    return df[["Date", "Location", "Measure", "Metric", "Value"]]


def rankings_from_sheets(sheets: dict) -> pd.DataFrame:
    """Stack the ranking sheets (one per measure) into one table with a Measure column."""
    out = []
    for name, sheet in sheets.items():
        sheet = sheet.iloc[:, :2]
        sheet.columns = ["Hospital", "Avg_Hours"]
        sheet["Measure"] = "FirstAssessment" if name.startswith("FirstAss") else name
        out.append(sheet)
    return pd.concat(out, ignore_index=True).dropna()


def ontario_rank(rankings: pd.DataFrame, measure: str, hospital: str) -> str:
    """Return the rank text, such as "#147 of 154". Ontario's own row is not counted."""
    r = rankings[(rankings["Measure"] == measure) & (rankings["Hospital"] != "Ontario")]
    mine = r.loc[r["Hospital"] == hospital, "Avg_Hours"]
    if mine.empty:
        return ""
    return f"#{(r['Avg_Hours'] < mine.iloc[0]).sum() + 1} of {len(r)}"
