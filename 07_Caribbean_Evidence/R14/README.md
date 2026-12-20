# R14 — Country Diagnostic Report Engine

Bridgewell Advisory | 19 December 2026 | Exploratory development intelligence

An executable, citation-linked country reporting layer over the pinned R13 evidence registry. The public outputs are 15 individual Markdown country briefs, a 180-row country-dimension matrix, a 630-row document acquisition worklist and a responsive, printable [country diagnostic dashboard](../../docs/r14/index.html). Country reports distinguish located publications from quantitative evidence and explicitly hold unresolved census records.

## Run from repository root

Python 3.11+ (standard library); Node for the optional dashboard simulation.
```powershell
python 07_Caribbean_Evidence/R14/country_profiles.py
python 07_Caribbean_Evidence/R14/build_dashboard.py
python -m unittest discover -s 07_Caribbean_Evidence/R14 -v
node 07_Caribbean_Evidence/R14/test_dashboard.js docs/r14/index.html
```

The generator checks both R13 input Git blob hashes against commit `c046c991381ff4c62f6a4edafc3310a773f754a1`. It refuses mutated or refreshed inputs. Refreshing the data requires a separately reviewed research release, not editing the hash to bypass validation.

## Acquire and independently replay additional WDI records

Use a new archive directory **outside this public repository**.
```powershell
$Out = Join-Path $HOME ("Documents\Bridgewell_Research_Archive\R14_WDI_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
python 07_Caribbean_Evidence/R13/fetch_wdi.py --out "$Out" --start 2000 --end 2024
python 07_Caribbean_Evidence/R14/validate_acquisition.py --run "$Out"
```
The replay verifies source URLs, raw file hashes, request scope, receipt inventory, exact normalized observations and recomputed common-year summaries. A partial run can pass replay while retaining failures. The verifier does not confer publication or commercial reuse permission, validate source methodology, or incorporate these results automatically. No fresh API series was acquired in the development environment (the direct API probe timed out). Tests use explicit synthetic success/null and failure fixtures.

## Interpretation

- Dimension categories are **evidence availability**, not a country-performance or vulnerability index.
- Screening evidence means at least one eligible report observation, a non-conflicted census screening row for population, or any observed historical internet-use record for digital readiness. It does not establish completion, freshness or quality.
- Conflict review takes priority for population where the R13 source conflict register has an entry. Numeric census headline is held; underlying disagreements remain visible.
- Document links only means at least one mapped document slot has a publication/result or discovery link but no eligible quantitative screening observation. Otherwise a dimension is an evidence gap.
- Document types can support more than one dimension. Counts summed across dimensions are not unique-document counts.
- The 2024 benchmark is an unweighted arithmetic mean/median of 13 observed sovereign members, not a population-weighted regional statistic. Suriname is missing in 2024; Montserrat is outside the archived WDI scope. No substitution of a latest available year or missing values with zero.
- Changes are only computed from the fixed 2015 and 2024 endpoints when both exist; they are not forecasts, causal estimates or policy impact.
- Source references and detailed observation locators are reproduced from R13. No new report text, protected microdata, independently reviewed sources, or client results.

## Consultancy application

Use the country brief as a desk-review starting point. Verify the national statistical office's most recent edition and methodological basis, acquire permitted aggregate data, identify stakeholders, review gaps with them, and establish a country-specific analytical scope before making recommendations. Do not present the 15 briefs as complete country assessments.

See [results/summary.json](results/summary.json), [dimension matrix](results/dimension_matrix.csv), [document worklist](results/document_worklist.csv), and [individual briefs](results/profiles/).
