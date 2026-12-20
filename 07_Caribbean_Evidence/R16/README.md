# R16 — Caribbean Inclusive Development Observatory

A reproducible extension of the R15 gender, development and race-relations observatory. This is independent Bridgewell research, not a UN, ILO, national statistical office or CARICOM institutional product. R15 remains a pinned historical release.

- [Integrated dashboard](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r16/)
- [Illustrated research note](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r16/research-report.html)
- [Research report](REPORT.md) and [validation and delivery protocol](PROTOCOL.md)
- [Regional source display snapshot](data/regional.csv), [national observations](data/national.csv), [series metadata](data/series.json), [source register](data/sources.json)
- [Long-form regional data, including explicit missing values](results/regional_long.csv), [coverage](results/coverage.csv), [summary](results/summary.json), [national diagnostics](results/national_diagnostics.csv).

## Reproduce
Python 3.10+ standard library; Node.js for DOM simulation. From repository root:
```powershell
Set-Location 07_Caribbean_Evidence/R16
python research.py
python build_dashboard.py
python build_report.py
python -m unittest -v test_research
node test_dashboard.js ../../docs/r16/index.html
```
R15's published dashboard_data.json is a required dependency; its SHA-256 is verified and its contents are unchanged in R16.

## Optional live data acquisition on your machine
Run after reviewing the script, from this directory, with a **new** review folder outside the Git repository:
```powershell
$Out = Join-Path $HOME ("Documents\Bridgewell_Research_Archive\R16_WDI_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
python acquire_wdi.py --out $Out
Get-Content "$Out\summary.json"
```
The utility fetches six WDI indicator/year combinations, saves raw JSON, hashes and source receipts, and compares new values with the pinned display snapshot. It never modifies repository data or publishes anything. Missing, revised, new and failed observations are visible. It was tested with offline fixtures only; no successful live API acquisition is claimed. A new provider vintage may differ even if the indicator year is the same.

## Quality status
68 numeric regional display observations across six indicators (90 scheduled member-series cells); 65 national observations in six members; 18 new sources and definitions. Data transcribed from official displayed WDI tables and indexed official reports. No raw PDFs, survey microdata, independently double-entered labels or survey-design uncertainty. No intersectional, predictive, causal, or population-wide claim based on non-probability IOM DTM data. No composite equality index, race-relations ranking or individual profiling. See report for reference years and limitations.
