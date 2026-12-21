# E01 — Economic, Fiscal & Commercial Intelligence Observatory

A Caribbean-first Bridgewell Advisory research pilot. [Open the public dashboard](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/economic-intelligence/).

## Release scope (21 December 2026)

- 35 jurisdictions tracked; 81 source entries (75 distinct URLs; 66 new entries and 15 inherited from R13).
- 91 published, rounded macroeconomic observations across 25 jurisdictions and five World Development Indicators: real GDP growth, GDP per capita, inflation, unemployment and merchandise trade.
- 61 selected fiscal records across Trinidad and Tobago, Jamaica, Guyana and Barbados; 22 compatible derived calculations.
- 25 budget entry points located, including single-vintage and agency-level documents; 420 document-acquisition tasks covering 12 document types per jurisdiction. This is a worklist, **not a claim that those documents have been downloaded**.
- Commercial and procurement sources registered; enterprise financial statements and granular trade, tender and market data are not yet acquired.

## Evidence and safeguards

The macro snapshot was manually transcribed from public WDI display tables, not obtained by a verified live API run. Published series may include estimates and revisions; unemployment is ILO-modelled. Fiscal values were manually transcribed from linked official documents and retain their original period, scale, currency, scope, page or table locator and budget stage. Measures such as approved, revised, proposed and actual expenditure are distinct. The Barbados draft and approved estimates are not equivalent to actual results. No missing data are imputed, currencies are not aggregated and no causality is claimed. Derived calculations use only compatible source fields; differences between plans are not execution rates.

Source registry statuses distinguish links located from numerical evidence transcribed and inherited R13 entries. A located source is an acquisition lead rather than independent certification of the complete dataset. Review official definitions, fiscal boundaries, licensing, source changes and publication dates before decisions or redistribution. This is independent research; not a live monitoring service, official endorsement, investment advice or client production system.

## Reproduce

From the repository root:

```sh
python 08_Economic_Intelligence/seed.py
python 08_Economic_Intelligence/build.py
cd 08_Economic_Intelligence
python -m unittest -v test_e01.py
node test_dashboard.js
```

The seed uses the existing R13 country/source registry plus curated records. The builder validates keys, observation integrity and source references and generates the self-contained dashboard. Input SHA-256 values are recorded in `data/summary.json`.

For a separate, explicitly reviewed historical WDI acquisition run on a networked machine:

```sh
python fetch_wdi.py --output ./private_wdi_run --start 2012 --end 2025
```

The adapter records raw responses, checksums, failures and missing values. It does not automatically replace the public snapshot or commit private output. Live API ingestion remains unverified.

## Next development phases

1. Obtain and validate 10–15 years of national budget estimates, revised estimates, outturns, fiscal reports, debt, audits and medium-term frameworks where accessible.
2. Expand and harmonise macro time series and document fiscal scope and comparability; independently review selected figures.
3. Integrate licensed trade, enterprise, investment, procurement and sector evidence. Add real-world data quality logs and provenance-controlled updates.
4. Build analyst-reviewed country briefs, sector opportunities, fiscal execution analyses and client decision support. Do not publish personal records or proprietary datasets.

See [validation record](VALIDATION.md) and [source registry](data/source_registry.csv).
