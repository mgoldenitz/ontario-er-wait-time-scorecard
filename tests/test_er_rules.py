"""Unit tests for the parsing and ranking rules in scripts/er_rules.py.

The fixtures are tiny and written inside each test, so the tests need no
network and no raw Ontario Health data.
"""
import pandas as pd

from scripts.er_rules import ontario_rank, parse_trend_file, rankings_from_sheets, tidy_trends

SITE_NAMES = {"CreditValley": "Credit Valley", "Mississauga": "Mississauga"}

# Four title lines are skipped, then the header row. Month rows start with yyyymm.
TREND_TEMPLATE = """Title line
Label line

Hospital name
Month,Ontario,Site
202507,{ont1},{site1}
202508,{ont2},{site2}
Total,1,2
"""


def write_trend(tmp_path, name, ont, site):
    path = tmp_path / name
    path.write_text(
        TREND_TEMPLATE.format(ont1=ont[0], ont2=ont[1], site1=site[0], site2=site[1]),
        encoding="utf-8",
    )
    return path


def test_parse_trend_file_keeps_month_rows_and_both_locations(tmp_path):
    path = write_trend(tmp_path, "CreditValley_LOSadmitted_avg.csv", ("17.7", "18.0"), ("NV", "26.0"))

    rows = parse_trend_file(path, SITE_NAMES)

    assert len(rows) == 4  # 2 months x (Ontario, Credit Valley); the "Total" row is dropped
    assert set(rows["Location"]) == {"Ontario", "Credit Valley"}
    assert set(rows["Measure"]) == {"LOSadmitted"}
    assert set(rows["Metric"]) == {"avg"}


def test_tidy_trends_turns_nv_into_blank_and_parses_dates(tmp_path):
    path = write_trend(tmp_path, "CreditValley_LOSadmitted_avg.csv", ("17.7", "18.0"), ("NV", "26.0"))

    df = tidy_trends([path], SITE_NAMES)

    site_july = df[(df["Location"] == "Credit Valley") & (df["Date"] == pd.Timestamp("2025-07-01"))]
    assert pd.isna(site_july["Value"].iloc[0])
    assert list(df.columns) == ["Date", "Location", "Measure", "Metric", "Value"]


def test_tidy_trends_keeps_one_ontario_row_per_month_across_files(tmp_path):
    # Every site file repeats the same Ontario values. Each month must appear once for Ontario.
    cv = write_trend(tmp_path, "CreditValley_LOSadmitted_avg.csv", ("17.7", "18.0"), ("20.0", "21.0"))
    mi = write_trend(tmp_path, "Mississauga_LOSadmitted_avg.csv", ("17.7", "18.0"), ("19.0", "22.0"))

    df = tidy_trends([cv, mi], SITE_NAMES)

    ontario = df[df["Location"] == "Ontario"]
    assert len(ontario) == 2  # two months, not four
    assert len(df[df["Location"] == "Credit Valley"]) == 2
    assert len(df[df["Location"] == "Mississauga"]) == 2


def test_rankings_from_sheets_maps_measure_names_and_drops_blank_rows():
    sheets = {
        "FirstAssessment 2026": pd.DataFrame({
            "Hospital": ["Ontario", "Trillium Health Partners-Mississauga", None],
            "Avg_Hours": [2.0, 1.5, None],
            "Extra": ["x", "y", "z"],
        }),
        "LOSlow": pd.DataFrame({"Hospital": ["Ontario"], "Avg_Hours": [3.2], "Extra": ["x"]}),
    }

    df = rankings_from_sheets(sheets)

    assert list(df.columns) == ["Hospital", "Avg_Hours", "Measure"]
    assert len(df) == 3  # the row with a blank hospital is dropped
    assert list(df["Measure"]) == ["FirstAssessment", "FirstAssessment", "LOSlow"]


def make_rankings():
    return pd.DataFrame({
        "Hospital": ["Alpha", "Bravo", "Charlie", "Ontario", "Alpha"],
        "Avg_Hours": [10.0, 20.0, 30.0, 15.0, 5.0],
        "Measure": ["LOSadmitted", "LOSadmitted", "LOSadmitted", "LOSadmitted", "LOSlow"],
    })


def test_ontario_rank_counts_hospitals_and_skips_the_ontario_row():
    rankings = make_rankings()

    assert ontario_rank(rankings, "LOSadmitted", "Bravo") == "#2 of 3"
    assert ontario_rank(rankings, "LOSadmitted", "Charlie") == "#3 of 3"


def test_ontario_rank_uses_only_the_requested_measure():
    rankings = make_rankings()

    assert ontario_rank(rankings, "LOSlow", "Alpha") == "#1 of 1"


def test_ontario_rank_gives_tied_hospitals_the_same_rank():
    rankings = pd.DataFrame({
        "Hospital": ["Alpha", "Bravo", "Charlie"],
        "Avg_Hours": [10.0, 10.0, 30.0],
        "Measure": ["LOSadmitted"] * 3,
    })

    assert ontario_rank(rankings, "LOSadmitted", "Alpha") == "#1 of 3"
    assert ontario_rank(rankings, "LOSadmitted", "Bravo") == "#1 of 3"
    assert ontario_rank(rankings, "LOSadmitted", "Charlie") == "#3 of 3"


def test_ontario_rank_returns_blank_for_a_hospital_not_in_the_table():
    assert ontario_rank(make_rankings(), "LOSadmitted", "Queensway Hlth") == ""
