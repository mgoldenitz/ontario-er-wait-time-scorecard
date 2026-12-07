# Methodology

This document gives the build steps, definitions and statistical details for the ER wait-time scorecard. The summary, key findings and setup steps are in the README.

## Definitions

Time to first assessment is the average hours from arrival until a doctor or nurse practitioner first assesses the patient. There is no provincial target for it.

Length of stay (LOS) is the average hours from arrival until the patient leaves the ED. Low urgency, sent home is CTAS 4 to 5, with a 4 h target. High urgency, sent home is CTAS 1 to 3, with an 8 h target. Admitted to hospital has an 8 h target. The provincial goal is 90% of patients within target.

Each site's status is Met at 90% or more, Near at 80 to 89.9%, and Missed below 80%. Ontario Health does not define a Near band. The report sets it.

Rank 1 is the shortest average wait. Tied hospitals share a rank, and Ontario is not ranked. The "vs last year" figure compares July 2026 with July 2025, the same month, to avoid seasonal effects.

Queensway Health Centre is an urgent care centre with no admissions. Its admitted measures are reported as "NV". It is not directly comparable to a full ED.

The three visit groups are low urgency, high urgency and admitted patients. They are counted separately and add up to 100 to 102% of total visits.

## Peer hospitals

The neighbouring peers are the William Osler, Halton Healthcare, Humber River and UHN Toronto Western EDs. They serve the same Peel, Halton and west Toronto area. The choice of peers is a judgement call.

## Caveats

Averages can hide extremes. A few very long stays can raise an average. Ontario Health's public data does not include medians or 90th percentiles for each site.

The volume and wait-time correlations come from 13 months per site. The report treats them as exploratory. Bed availability fits the data, but no occupancy or staffing data was available to test it.

The rankings are for July 2026 only. They can shift from month to month. Figures lag about two months, and the latest figures are for July 2026.

## Build steps

The Power BI report is built in these steps.

- Power Query combines 30 CSV exports from one folder. It splits each file name into site, measure and metric. It converts `202507`-style months to dates, handles the "NV" and "NDA" codes, and unpivots the data so Ontario is its own row (533 rows). It also stacks the four-sheet ranking workbook into one table.
- The data model has a measure lookup table (labels, targets, sort order). It has one-to-many relationships to the trend and ranking tables.
- DAX measures calculate latest-month values, the Ontario benchmark (`CALCULATE`), the gap to Ontario, target status, the provincial rank with ties, the year-over-year change (`EDATE`), dynamic titles and colours for conditional formatting.
- The report uses synced slicers, edited visual interactions, dynamic chart titles and a constant goal line. It uses the same custom theme as the previous project.
- A hidden QA page in the report was cross-checked against the Python output.

## Python check

`er_analysis.py` rebuilds the data model from the raw exports. It reproduces the report numbers, including the scorecard, the patient mix and the volume and wait-time correlations. The parsing and ranking functions are in `scripts/er_rules.py`. The tests in `tests/` check them with small inline fixtures.

The correlations use Pearson r over 13 months for each site. Each r shows how monthly ED visits move with the average hours for one measure.

## Regression

The regression uses ordinary least squares (statsmodels). It has one row per site-month for Mississauga and Credit Valley, which is 26 rows. Queensway is left out because it has no admissions. The site term is Credit Valley's gap in hours relative to Mississauga.

The model adds monthly visits (in thousands), the share of visits that were admitted, and the share of visits that were high urgency and sent home. It uses HC3 standard errors, which suit a small sample. The admitted-patient gap goes from 7.3 h unadjusted to 8.3 h with volume and patient mix in the model. It goes to 9.4 h when Ontario's monthly level is also included. The time-to-first-doctor gap stays at about 0.9 h.

The regression chart is `docs/images/regression-gap.png`.

## Report pages

The Scorecard page shows KPI cards and a table for the selected site. The table has the value against Ontario, the gap, the percentage within target, a Met, Near or Missed status, the provincial rank and the change from last year.

The Trends page shows a 13-month trend for any measure. It compares the selected site with Ontario and shows the percentage within target against the 90% goal.

The Province ranking page lists every Ontario ED from shortest to longest wait. It places Trillium against neighbouring EDs in Peel, Halton and west Toronto.

The Volume and patient mix page shows the share of visits by patient type, the monthly visits and a scatter plot of monthly volume against wait time.

The Methods and caveats page gives the data source, the definitions, the build steps and the limitations.

![Trends page](docs/images/trends.png)

![Province ranking page](docs/images/province-ranking.png)

![Volume and patient mix page](docs/images/volume-patient-mix.png)

![Methods and caveats page](docs/images/methods.png)

## Data flow

![Data flow](docs/images/diagram-dataflow.svg)

Ontario Health exports to the Power BI scorecard. `er_analysis.py` checks the result.
