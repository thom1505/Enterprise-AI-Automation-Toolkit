# E02 — Caribbean historical fiscal intelligence

Pilot assembled 21 December 2026. Extends [E01](../README.md) with manually transcribed annual fiscal operations, debt, selected national macroeconomic indicators and matched budget execution comparisons. Open the [dashboard](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/economic-history/).

## Reproduce

From the repository root, run `python 08_Economic_Intelligence/E02/build.py` (Python 3, standard library). The script embeds selected numerical source rows with explicit document locators. It writes the CSV tables and summary here, and regenerates the static dashboard under docs/economic-history. No credentials, commercial services, package installation or external network are needed.

- [Observations](data/observations.csv): long-form records; one value per country, period, scope, metric, status and source.
- [Source register](data/sources.csv): original publication links, vintage, table locators, scope, fiscal calendar and interpretive notes.
- [Matched budget comparisons](data/variance.csv): actual or published historical outturn less plan; execution percentage = outturn / plan × 100.
- [Coverage](data/coverage.csv): historical, nonhistorical-only and missing year-end labels, 2012–2025.
- [Summary](data/summary.json): counts and coverage.

## Interpretation

Amounts use nominal local currency millions. Calendar year (Guyana) and fiscal years ending September (T&T) or March (Jamaica and Barbados) are not combined. Annual macroeconomic measures retain their own period basis. No inflation adjustment, FX conversion or pooling is performed. Revenue and grants, total revenue, tax, current expenditure, capital expenditure, capital plus net lending and different balance/debt definitions are distinct. Guyana's oil-era revenue includes NRF transfers; do not interpret revenue growth as tax growth. Barbados's capital and net lending is not a proxy for capital alone. T&T household and education-institution transfers are not full ministry/sector expenditures.

Historical published means a past-period column not explicitly labelled actual in the source table; historical revised means the source flags revision. Provisional, budget, revised budget, estimate and projection are separate categories. The historical chart selects the latest collected vintage per period after filtering status; the register retains duplicates across vintages. A missing value is never zero-filled. Budget comparisons use the explicit pairing list in build.py, not an unconstrained join; use the stated outturn status, and verify scope and source before interpreting results. Figures may differ marginally because of official rounding or changes in definition.

## Limitations and next steps

This is a selected-source pilot, not a complete archival collection or audited dataset. Manual transcription and source selection require independent verification against the original PDFs before professional financial use. Publication names, table locators and links are supplied; original PDFs are not redistributed. Source tables published online may change. Some page fragments may be interpreted differently by PDF readers; printed locator is also supplied. The Barbados 2023–24 macro entries have conservatively been marked estimated. Coverage includes no Guyana debt history, limited Jamaica and Barbados debt history, missing Guyana historical periods, and limited national macro indicators. E01 contains a separate macroeconomic source registry. Full sector budgets, programme execution, procurement awards, trade, enterprise accounts and other Caribbean countries remain to be acquired. Do not equate source table entries or data rows with unique documents or independent observations.
