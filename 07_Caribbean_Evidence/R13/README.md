# R13 — Caribbean Country Statistics and Development Evidence Library

**Bridgewell Advisory | Independent development research | 19 December 2026**

R13 turns the country-document research brief into an executable, versioned discovery and aggregate-analysis layer. It is a starting inventory, not a comprehensive library. All 15 CARICOM full members are in scope, including Montserrat. Source URLs lead to official national, regional and international sources. The initial 76 records include 28 reports or published result entries; 20 of 630 country × document-family slots have a specifically identified publication/results record, 14 have only a discovery link and 596 remain to be located. An indexed source is not a downloaded report.

## Run
From repository root (Python 3.11+, standard library only for analysis):
```powershell
python 07_Caribbean_Evidence/R13/evidence.py
python 07_Caribbean_Evidence/R13/build_dashboard.py
python 07_Caribbean_Evidence/R13/query_evidence.py --country TTO --dimension 8 --terms water
python -m unittest discover -s 07_Caribbean_Evidence/R13 -v
node 07_Caribbean_Evidence/R13/test_dashboard.js docs/r13/index.html
```

Open [the interactive directory](../../docs/r13/index.html) or the [research report](REPORT.md). The committed dashboard is a self-contained static HTML file. The CLI search returns only matching extracted observations and metadata with original citation locations, not LLM-generated answers or retrieval over full documents.

### Optional fresh World Bank acquisition on a network-connected computer
Run **outside the public repository** using a new archive location:
```powershell
$Out = Join-Path $HOME ("Documents\Bridgewell_Research_Archive\R13_WDI_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
python 07_Caribbean_Evidence/R13/fetch_wdi.py --out "$Out" --start 2000 --end 2024
```
The runner requests 22 public aggregate WDI indicators (subject to actual availability) from the World Bank Indicators API for 14 sovereign CARICOM countries, preserves raw response bytes, source URLs and SHA-256, verifies source/series/country/year/inventory, retains nulls/absent records, records individual series failures, and computes unweighted same-year summaries only for designated indicators. National poverty lines, Gini, net migration and net ODA are kept country-specific by default; no cross-country ranking. Montserrat is excluded from this WDI scope, not the evidence library. World Bank series do not replace primary national data. Run again into a new directory for a new data vintage. No results from a fresh multi-indicator acquisition have been included in this release; the development environment could not execute the live API request. Review raw metadata, usage permissions and numerical output before publication.

## Data and derived evidence
- `data/countries.json`: ISO3 scope and WDI eligibility.
- `data/document_types.json`: 42 document families, including the five components of an enhanced poverty assessment (SLC/HBS plus PPA, institutional, macro-social, and poverty-vulnerability mapping), and related strategy/legislation families.
- `data/dimensions.json`: 12 country-diagnostic dimensions.
- `data/sources.json`: public source metadata, publishing authority, reference period (when established), verification date, access and rights caveats.
- `results/document_inventory.csv`: 630 work items; not-yet-located means not verified yet, not that the country never produced it.
- `data/census_snapshots.json` and `results/census_conflicts.csv`: small factual transcriptions from two CARICOM views, plus national-source checks. BHS/KNA/MSR discrepancies are held from derived comparisons.
- `data/report_observations.json` and `results/selected_report_observations.csv`: selected, cited national aggregate observations. No synthetic figures, private records, full PDF copies, or restricted microdata.
- `results/archived_internet_use.csv`: 350 rows reproduced from the existing frozen R7c input, including 343 observations and 7 source nulls. Input SHA-256 and Git blob were checked against the R12 repository version.
- `data/wdi_indicators.json`: proposed acquisition catalogue; source-specific metadata and licence must be checked at acquisition.
- `results/diagnostics.csv`: descriptive scenario and time-difference calculations; no pooling of noncomparable poverty definitions.
- `results/summary.json`: scope and limitations.

## Consultancy workflow
Start with a country and a diagnostic dimension. Identify an exact national edition and verify methodology, reference period, denominator, coverage, geographic level, uncertainty and permitted use. Acquire permitted aggregates and extract the page/table locator. Reconcile competing editions with the national statistics office. Use report-derived facts and same-year compatible series to describe the situation; validate administrative or survey evidence with stakeholders. Keep a citation and a gap register. Use sector strategy documents for programme alignment after reviewing their operative period. No automatic policy approval or claim of causality.

## Data governance
This **public** repository contains source metadata and small factual published aggregates only. All report text, PDF files, third-party datasets, client information, microdata and credentials remain outside it unless redistribution is expressly authorized. Link access is not a commercial use licence. IPUMS International expressly prohibits commercial use and redistribution of its microdata; MICS and DHS require authorization and their own use terms. Record consent, purpose, licence, version and attribution before importing any dataset. The archived WDI/ITU internet series is attributed; its current official indicator page states CC BY 4.0. Other WDI series may have separate restrictions.

No production knowledge system, document ingestion of licensed full-text, independent human review, publication acceptance or client outcomes are claimed.
