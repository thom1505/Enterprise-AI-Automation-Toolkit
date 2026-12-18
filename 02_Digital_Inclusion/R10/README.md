# R10 — Conference review and decision-robustness audit

This revision consolidates the R8.1 forecast benchmark, R9 policy loss diagnostics and R9.2 Caribbean country-risk analysis. It adds a separate standard-library audit and an exploratory maximum-regret calculation. Existing prediction, source, policy and country-risk data files remain unmodified. No method was refitted or selected for deployment.

- [Integrated review manuscript](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r10/research-paper.html)
- [Country-risk scenario explorer](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r9-2/dashboard.html)
- [Audit receipt](results/AUDIT.json) and [all 22 regret comparisons](results/decision_regret.csv)
- [Reviewer protocol and revision checklist](REVIEW_PROTOCOL.md)
- [Prospective validation plan (proposed, not registered)](PROSPECTIVE_PLAN.md)

## Run the audit

From the repository root, in PowerShell or a shell with Python 3.11+:

```powershell
python -m unittest discover -s 02_Digital_Inclusion/R10 -p "test_audit_r10.py" -v
python 02_Digital_Inclusion/R10/audit_r10.py --repo . --out ../Bridgewell_R10_Replay
node 02_Digital_Inclusion/R10/test_dashboard_r10.js .
```

Choose a new output directory; the script intentionally fails if the directory exists. The audit reads and validates the frozen R8.1 byte-level manifest and raw source hashes, including CRLF bytes. If a checkout normalises protected evidence, retrieve the exact original Git blob rather than weakening the hash checks. The R10 tests do not modify original files. Node is optional for scientific data checks. The Python audit relies only on the standard library.

The optional figure builder uses matplotlib:

```powershell
python 02_Digital_Inclusion/R10/plot_regret.py 02_Digital_Inclusion/R10/results/decision_regret.csv ../decision_regret.png
```

The optional browser acceptance script requires Playwright and a working Chromium installation:

```powershell
python 02_Digital_Inclusion/R10/browser_acceptance.py
```

The Node test is a simulated DOM check, not a browser accessibility certification.

## Results and limits

On the verified archived source commit 3a86bbcb593dd27b56d5fcfff112bfbbb0a3d607, all ten published R8.1 manifest entries and the two frozen source JSON hashes matched. 3,344 predictions were reconstructed against raw target values and exact coverage, including two fixed baseline checks; 33 aggregate metrics, 396 R9 policy diagnostics, 65 omission results, 22 country-weight metrics, 66 prior-year band results and 110 country-risk scenarios were independently recalculated from the archive. This is a separate computational implementation by the same project, not external reviewer validation.

The observed maximum regret across all illustrative country weights is lowest for Gompertz (0.266 pp rolling origin, 0.306 pp country holdout), narrowly ahead of local drift (0.279 and 0.321 pp). Fixed ridge is 0.371 and 0.425 pp. The full calculation considers 11 methods. Regret is relative to the best retrospective candidate at each weight; differences are not inferential tests or estimates of future loss. No new model is adopted.

R8.1 archived full refit replay, bootstrap evidence and source receipts remain distinct evidence. R10 does not certify those computations anew. 117 Caribbean cells per design and 70 Pacific cells are eligible; repeated predictions are not independent observations. Geographic holdout uses the same ITU/WDI source. National rates do not measure household-level equity or comprehensive digital inclusion.

Author and venue approval, independent data/method review, real prospective vintages, and validated implementation outcomes remain outstanding. The revised HTML is a working review manuscript, not an anonymised or accepted paper. The older R8.1 PDF is archived, not the R10 version.
