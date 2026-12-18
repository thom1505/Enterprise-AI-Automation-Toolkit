# R4a Digital Inclusion — evidence-based Caribbean baseline

Independent Bridgewell prototype with one verified public source, 14 latest displayed observations, 13 common-year comparisons, four illustrative target scenarios and a consultancy toolkit. No synthetic numeric inputs in the baseline. No composite inclusion index.

## Reproduce offline
Requires Python 3.11+; no third-party packages for analytical code.

From this directory:
```powershell
py -3.11 -m unittest discover -v -p "test_*.py"
py -3.11 inclusion.py --output "$HOME\Documents\Bridgewell_Research_Archive\R4a_offline_new"
```

Choose a new output directory for each run. The published baseline is in results/; the source CSV and provenance ledger are in data/. The dashboard is in docs/digital-inclusion.html at repo root. The interactive target is illustrative and is not a policy benchmark endorsed by ITU.

## Optional official API refresh
```powershell
py -3.11 collect_wdi.py --output "$HOME\Documents\Bridgewell_Research_Archive\R4a_WDI_new"
```
Network required. Fetches 2020–2024 annual WDI data for internet use, female/male internet use and fixed broadband subscriptions, yielding a planned grid of 280 cells. Preserves raw JSON and hashes, distinguishes reported null from absent rows, and computes only same-year paired gender differences and endpoint changes. Empty/missing values are not zero. Live API execution has not been verified in the development environment; parser tests use synthetic fixtures **only for software validation**. Do not publish a refresh until inspection, source reconciliation, and consistency checks. This does not cover affordability, disability, rural geography or other UMC dimensions.

## Deliverables and evidence
- [Results](results/REPORT.md), [summary](results/summary.json)
- [Data/source provenance](data/SOURCES.md)
- [Consultancy toolkit](CONSULTANCY_TOOLKIT.md)
- [Protocol and next research gate](PROTOCOL.md)
- [Validation](VALIDATION.md)

No real client work, individual data, stakeholder engagement or field impacts are claimed.
