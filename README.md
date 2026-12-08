# Ontario ER wait-time scorecard: Trillium Health Partners

This is a five-page Power BI scorecard. It compares emergency department (ED) wait times at Trillium Health Partners' three Mississauga-area sites with the Ontario average, the provincial targets and neighbouring hospitals. The data is 13 months of public Ontario Health reporting (July 2025 to July 2026) and a July 2026 provincial ranking of 150+ EDs.

![Scorecard page](docs/images/scorecard.png)

## Key findings

In July 2026, 15.4% of admitted patients at Credit Valley and 27.4% at Mississauga left the ED within the 8-hour target. The Ontario figure was 28.2%, and the provincial goal is 90%.

Credit Valley ranks in the bottom fifth of Ontario EDs on three of four measures. The exception is time in the ED for low-urgency patients who are sent home (#127 of 164). For admitted patients' time in the ED, it ranks #147 of 154, at 26.0 h against 17.7 h for Ontario.

Two nearby EDs rank even lower: Osler Etobicoke (27.2 h, #148) and Brampton Civic (30.1 h, #150). Humber River (13.3 h) and Halton Milton (16.2 h) are below the Ontario average. This pattern fits inpatient bed pressure across Peel and neighbouring regions.

Mississauga and Credit Valley each see about 9,300 to 9,400 visits a month. About 17% of patients are admitted at each site. Credit Valley patients still wait longer on every measure. In a regression across 26 site-months, Credit Valley's admitted patients spend 7.3 h longer in the ED than Mississauga's. After adjusting for monthly volume and patient mix, the gap is 8.3 h (95% CI 2.2 to 14.5).

Time to first doctor rises with monthly volume (r = 0.48 to 0.62). Admitted patients' time in the ED does not (r = -0.10 to -0.60). This is consistent with bed availability driving admitted-patient delays, with ED demand playing a smaller part.

Mississauga's admitted patients spent 3.9 h less in the ED in July 2026 than in July 2025. The monthly average peaked at 32.0 h in September 2025 and was 20.9 h in July 2026.

With 13 months per site, the volume and wait-time correlations and the regression are exploratory. They do not prove cause.

## Dashboard

A static PDF of all five pages is `dashboard/ER_Wait_Time_Scorecard.pdf`. The Power BI file is not in this repository, because its model stores the Ontario Health data (see [Data](#data)).

The five pages are the Scorecard (KPI cards and a site table), Trends (13-month trends against Ontario and the 90% goal), Province ranking (every Ontario ED from shortest to longest wait), Volume and patient mix, and Methods and caveats. Page images and build notes are in `docs/methodology.md`.

![Regression: Credit Valley's gap before and after adjustment](docs/images/regression-gap.png)

*Credit Valley's gap compared with Mississauga, with 95% confidence intervals (OLS, 26 site-months). The gap does not shrink after adjusting for monthly volume and patient mix, so higher monthly volume and a different patient mix do not explain it. Created with `er_analysis.py`.*

## Quick start

1. Install the Python packages: `pip install -r requirements.txt`.
2. Download the source files as described in `data/README.md`.
3. Run the analysis: `python er_analysis.py`, or `./run_all.sh` in Git Bash.

## How to reproduce

1. Clone the repository and open its folder.
2. Install the packages in `requirements.txt` with `pip install -r requirements.txt`. The code uses Python 3.13 in CI.
3. Download the 30 monthly trend exports and the July 2026 hospital ranking workbook. Save them in `data/trends/` and as `data/hospital_rankings_2026-07.xlsx`. The steps are in `data/README.md`.
4. Run `python er_analysis.py`. It prints the scorecard, the patient mix, the correlations and the regression. It also writes `docs/images/regression-gap.png`.
5. Check the code and the tests: `pip install pytest==9.2.0 ruff==0.17.6`, then `ruff check .` and `pytest`. The tests need no data and no network.
6. To rebuild the report in Power BI Desktop, follow the Power Query and DAX steps in `docs/methodology.md` and apply the theme `dashboard/Clean_Report_Theme.json`.

## Repository contents

- `dashboard/`: the PDF export and the report theme (`Clean_Report_Theme.json`).
- `er_analysis.py`: the analysis script. It rebuilds the data model, reproduces the report numbers and runs the regression.
- `scripts/er_rules.py`: the parsing and ranking functions that `er_analysis.py` uses.
- `tests/`: pytest unit tests for those functions.
- `data/README.md`: how to download the 30 monthly CSV exports and the July 2026 hospital comparison table. The files are not stored here.
- `docs/methodology.md`: how the report was built, the definitions, and the regression details.
- `docs/images/`: page screenshots, the regression chart and the data flow diagram.
- `requirements.txt`, `ruff.toml`, `run_all.sh`, `.github/workflows/tests.yml`: package versions, lint settings, the run script and the CI workflow.

## Limitations

The data is aggregated. It is public reporting from Ontario Health, and no patient-level data was used. Averages can hide a few very long stays. The report has no occupancy or staffing data, so it cannot test bed availability directly. Each site has 13 months of data, and the regression uses 26 site-months. Months within one site are not independent, so the results are exploratory. The rankings cover July 2026 only. Queensway Health Centre is an urgent care centre with no admitted patients. It is not directly comparable to a full ED, and it is left out of the regression. Some cells in the exports hold "NV" or "NDA" codes instead of numbers. The analysis reads these cells as blank.

## Data

The data is from Ontario Health, [Time Spent in Emergency Departments](https://ontariohealth.ca/system/reporting/performance/time-spent-in-emergency-departments), based on the National Ambulatory Care Reporting System (NACRS) from the Canadian Institute for Health Information (CIHI). It was exported in September 2026.

The raw exports are not stored in this repository, because Ontario Health's [Terms & Conditions](https://ontariohealth.ca/terms-conditions.html) require written permission to reproduce content from its website except for personal use. For the same reason, the Power BI file is not stored here: its model holds the same data.

The code is licensed under the MIT License (see LICENSE). Each data source keeps its own licence and terms.

## Author

Michael Goldenitz, Applied Data Analytics and Visualization, Sheridan College. HBSc Psychology and Philosophy, University of Toronto Mississauga.
[LinkedIn](https://www.linkedin.com/in/michael-goldenitz/) · [GitHub](https://github.com/mgoldenitz)
