# E03 — Caribbean sectoral investment and commercial intelligence

[Dashboard](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/sector-commercial/) · [E02 historical fiscal intelligence](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/economic-history/) · [E01 source observatory](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/economic-intelligence/)

## Purpose

Support evidence-led market scoping for Bridgewell across four pilot economies. Data were manually extracted from selected public official budget tables, World Bank WITS / UN Comtrade profiles, World Bank Enterprise Surveys, IDB project records and CDB contract notices. The snapshot was assembled 21 December 2026. It is **not a comprehensive market census, real-time tender feed, investment recommendation, forecast or original survey**.

## Data and interpretation

- `sector.csv`: original raw amounts, units, currency, converted local-currency millions, fiscal period, publication vintage, classification and status. Selected items only; never sum across sources, stages, currencies or overlapping programme allocations. Trinidad and Tobago ministry heads may change across reorganizations. Barbados functional Table 5 change/difference columns and totals require reconciliation; only individual printed values are transcribed. Barbados vintages remain separate. Jamaica values are as-presented consolidated estimates, not confirmed approved allocations. Guyana programme allocations can overlap broader policy totals. Do not infer execution from revised estimates.
- `trade.csv`: 2023 reported merchandise trade (exports FOB, imports CIF) with top five reported partners and HS6 product categories per flow, processing stages and totals. Product names abbreviated, not customs codes; original USD thousand values normalized to USD million. Reported shares retained. No missing-data imputation; processing-stage and partner totals may not reconcile to trade totals. No services.
- `enterprise.csv`: selected survey-weighted business indicators from Jamaica 2024, Barbados 2023, Guyana 2010 (fieldwork 2011). Missing values kept blank. Survey-wide sample size is not the denominator for each indicator. Trinidad and Tobago not ingested; Guyana figures are historical.
- `projects.csv`: a selected IDB implementation-stage sample. Original approved financing is not spending, a disbursement, uncommitted balance or procurement envelope. Related operations can overlap. No aggregation or attribution of regional commitments to one country.
- `awards.csv`: eight historical CDB-published award notices, retaining currencies and reported date types. Tax basis and funding noted where explicit. Regional awards classified by project beneficiaries, not supplier location. No awards in the initial TTO/Jamaica country-specific sample; this is a coverage gap, not absence of contracting.
- `sources.csv`: publisher, source URL, locator, access date, category. Procurement portals are discovery links, not ingested solicitation records. Verify current eligibility and deadlines on official portals.

## Practical workflow

Filter country and sector; distinguish policy allocations from actual expenditure; review the relevant lender operations; follow official procurement plans and national portals; verify the scope, delivery requirements, financing, conflict-of-interest and submission deadline before prospecting. Historical awards can inform comparable scope research but are not prevailing rates.

## Reproduce and verify

From the repository root, run `python 08_Economic_Intelligence/E03/build.py` and `python 08_Economic_Intelligence/E03/validate.py`. No network is required for deterministic regeneration from the manually transcribed tables. This validation tests internal consistency, provenance keys and payload parity, not independent re-extraction of all numerical source data. Source-specific verification and broader coverage remain work for subsequent releases.
