# R8 — Scientifically revised internet-use forecasting benchmark

## Status
- Caribbean exploratory computation: executed, 11 methods × 2 designs × 117 eligible country-years = 2,574 prediction records.
- 126 folds; all 936 unchanged R7c predictions agree within 9.88e-13 percentage points.
- Eleven-method MAE and RMSE tables, missingness, tail errors, 30,000 resampling draws per design summarized across three dependence specifications, and fourteen fixed-ridge training-country deletion refits.
- No Pacific external data were retrieved or scored in this revision environment (HTTP/API/browser failure). The exact 13-economy protocol is locked locally before acquisition. No external-source empirical replication or human peer review.
- Dashboard calculation tests: 600 combinations (36 empty), all passed in a simulated DOM. No real-browser visual/mobile/accessibility certification.
- Conference draft: about 5,600 whitespace-separated words including tables and references, not submitted. Author/venue review and eventual independent validation still required.

## Reproduce in an isolated environment
From the repository root, use Python 3.11 or 3.12 in a new environment. The original R7c raw file and predictions must retain their hashes and locations. Install requirements-review.txt. The package was executed with Python 3.12.16 and the pinned Python library versions (see results/summary.json). Other platforms may introduce numerical variation; the fixed-method parity gate deliberately fails if the difference exceeds 1e-7 pp.

```powershell
python -B -m unittest discover -s 02_Digital_Inclusion/R8 -p test_r8.py -v
python -B 02_Digital_Inclusion/R8/run_r8.py --repo . --out "$HOME/Documents/Bridgewell_R8_Review/results_caribbean"
python -B 02_Digital_Inclusion/R8/build_publication.py --results "$HOME/Documents/Bridgewell_R8_Review/results_caribbean" --docs "$HOME/Documents/Bridgewell_R8_Review/docs_caribbean"
python -B 02_Digital_Inclusion/R8/validate_r8.py --results "$HOME/Documents/Bridgewell_R8_Review/results_caribbean" --docs "$HOME/Documents/Bridgewell_R8_Review/docs_caribbean"
```

Use a NEW results directory. Node is optional for JS parity checks; if unavailable the validator clearly records a skipped JS gate. Use --require-js to fail if absent. This package contains actual executed Caribbean results and generated HTML/PDF. The package's Windows installer can add R8 without replacing R7d. For the external test, use the installer with -RunExternal; it creates a new private timestamped evidence archive, downloads the fixed official WDI URL, records the receipt, calculates all comparisons, builds an external-review manuscript/dashboard and validates them. It does not publish external results without review.

## Data and citation
Source: International Telecommunication Union, World Telecommunication/ICT Indicators Database via World Bank WDI, IT.NET.USER.ZS. Data license per indicator: CC BY 4.0; cite ITU. Original raw and source receipt remain in the R7c snapshot; the R8 results carry the protocol and raw hash. Latest revised records are not historical release vintages. Predeclared Pacific test is external geography with the same provider, not independent-source validation. The 0.25 pp margin is an unvalidated planning illustration.

Use docs/r8/research-paper.html and docs/r8/Bridgewell_R8_Conference_Manuscript.pdf for review, docs/r8/dashboard.html for exploration. The paper is a draft, not peer-reviewed. Do not replace the historical R7d evidence. Actual rights, author names, contributions, affiliations and conference disclosure must be verified by the human authors.
