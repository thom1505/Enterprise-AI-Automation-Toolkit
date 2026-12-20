# Duplicate-file and preservation audit

Baseline inspected: [`d98a9371cd1ddf03bab2176df1da186d28637b6e`](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/commit/d98a9371cd1ddf03bab2176df1da186d28637b6e).

- 601 tracked file paths.
- 53 groups of exactly equal Git blob IDs; 53 additional file paths in those groups.
- 1,877,078 logical repeated bytes. Git content-addressing already stores identical blob content once; this is not a claim about repository download savings.
- The original long README is superseded by the discipline-based index, not duplicated into another live file. It is accessible at the pinned baseline commit.
- The initial catalogue commit preserved the existing client demonstrator byte-for-byte as `docs/client-platform.html`. The follow-up navigation cleanup removes duplicated research panels and links to the canonical directory; the original remains in the pinned baseline commit. All pre-existing client element IDs, tool handlers, research datasets and model logic are retained. Old homepage fragments are forwarded to the corresponding visible client section.
- All original research release files, figures, manuscripts and relative dashboard URLs (apart from the home entry point) remain in place. Snapshot and web-serving copies are retained to avoid breaking replay manifests, published graphics or software imports.

## Exact duplicate groups in the baseline

The listing is an audit for later removal decisions, not a deletion list. Revalidate dependencies and hashes before altering a snapshot or serving path.

- `1f65faec0fef` (2,506 bytes): `02_Digital_Inclusion/R11/results/synthetic_run/freeze/history.json` / `02_Digital_Inclusion/R11/results/synthetic_run/inputs/history.json`
- `bd95dfe6180a` (2,259 bytes): `02_Digital_Inclusion/R11/results/synthetic_run/freeze/history.raw` / `02_Digital_Inclusion/R11/results/synthetic_run/inputs/history.raw`
- `67124b694a11` (505 bytes): `02_Digital_Inclusion/R11/results/synthetic_run/freeze/protocol.json` / `02_Digital_Inclusion/R11/results/synthetic_run/inputs/protocol.json`
- `5d6a5a281a02` (1,184 bytes): `02_Digital_Inclusion/R11/results/synthetic_run/inputs/outcomes.json` / `02_Digital_Inclusion/R11/results/synthetic_run/score/outcomes.json`
- `243601bf6eac` (937 bytes): `02_Digital_Inclusion/R11/results/synthetic_run/inputs/outcomes.raw` / `02_Digital_Inclusion/R11/results/synthetic_run/score/outcomes.raw`
- `721dbdb81220` (192 bytes): `02_Digital_Inclusion/R7b/.gitattributes` / `02_Digital_Inclusion/R7c/r7b_snapshot/.gitattributes`
- `373ed101153b` (28 bytes): `02_Digital_Inclusion/R7b/.gitignore` / `02_Digital_Inclusion/R7c/r7b_snapshot/.gitignore`
- `740c066e7285` (2,810 bytes): `02_Digital_Inclusion/R7b/PROTOCOL.md` / `02_Digital_Inclusion/R7c/r7b_snapshot/PROTOCOL.md`
- `c7a0802fdc04` (1,549 bytes): `02_Digital_Inclusion/R7b/README.md` / `02_Digital_Inclusion/R7c/r7b_snapshot/README.md`
- `62d1f9740fdd` (90 bytes): `02_Digital_Inclusion/R7b/bridgewell_ml/__init__.py` / `02_Digital_Inclusion/R7c/r7b_snapshot/bridgewell_ml/__init__.py`
- `156b3b567254` (5,725 bytes): `02_Digital_Inclusion/R7b/bridgewell_ml/data.py` / `02_Digital_Inclusion/R7c/r7b_snapshot/bridgewell_ml/data.py`
- `63e0814a366c` (4,945 bytes): `02_Digital_Inclusion/R7b/bridgewell_ml/model.py` / `02_Digital_Inclusion/R7c/r7b_snapshot/bridgewell_ml/model.py`
- `be630eafc5ee` (16,631 bytes): `02_Digital_Inclusion/R7b/bridgewell_ml/report.py` / `02_Digital_Inclusion/R7c/r7b_snapshot/bridgewell_ml/report.py`
- `f021f06c414b` (6,302 bytes): `02_Digital_Inclusion/R7b/bridgewell_ml/study.py` / `02_Digital_Inclusion/R7c/r7b_snapshot/bridgewell_ml/study.py`
- `73ab6cb67e23` (251 bytes): `02_Digital_Inclusion/R7b/requirements.txt` / `02_Digital_Inclusion/R7c/r7b_snapshot/requirements.txt`
- `3a7259f7ff2c` (279,924 bytes): `02_Digital_Inclusion/R7b/results/R7b_Research_Appendix.pdf` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/R7b_Research_Appendix.pdf`
- `3e639c3670ba` (4,701 bytes): `02_Digital_Inclusion/R7b/results/REPORT.md` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/REPORT.md`
- `478299dfb57b` (6,792 bytes): `02_Digital_Inclusion/R7b/results/coverage.csv` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/coverage.csv`
- `3261e2d4890b` (2,847 bytes): `02_Digital_Inclusion/R7b/results/environment.json` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/environment.json`
- `3d50cefb8f39` (56,587 bytes): `02_Digital_Inclusion/R7b/results/figures/01_model_mae.png` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/figures/01_model_mae.png`
- `441d62c52232` (69,675 bytes): `02_Digital_Inclusion/R7b/results/figures/02_observed_estimated.png` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/figures/02_observed_estimated.png`
- `c54128d50c5d` (41,122 bytes): `02_Digital_Inclusion/R7b/results/figures/03_country_errors.png` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/figures/03_country_errors.png`
- `7e6c2b1787f5` (39,354 bytes): `02_Digital_Inclusion/R7b/results/figures/04_availability.png` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/figures/04_availability.png`
- `b628f5ab1fe1` (31,623 bytes): `02_Digital_Inclusion/R7b/results/figures/05_year_bias.png` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/figures/05_year_bias.png`
- `2017d0628950` (16,030 bytes): `02_Digital_Inclusion/R7b/results/model_panel.csv` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/model_panel.csv`
- `5100cbf874ae` (23,154 bytes): `02_Digital_Inclusion/R7b/results/observations.csv` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/observations.csv`
- `8ac71b4421c2` (99,453 bytes): `02_Digital_Inclusion/R7b/results/raw_wdi.json` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json`
- `186eb3ca321e` (283 bytes): `02_Digital_Inclusion/R7b/results/run_verification.json` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/run_verification.json`
- `69298fa9b3ea` (549 bytes): `02_Digital_Inclusion/R7b/results/source_receipt.json` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/source_receipt.json`
- `1d338872b8d1` (15,094 bytes): `02_Digital_Inclusion/R7b/results/summary.json` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/summary.json`
- `e9daac299129` (7,455 bytes): `02_Digital_Inclusion/R7b/results/test_predictions.csv` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/test_predictions.csv`
- `9b31bb345775` (10,450 bytes): `02_Digital_Inclusion/R7b/results/validation_predictions.csv` / `02_Digital_Inclusion/R7c/r7b_snapshot/results/validation_predictions.csv`
- `d82928fa2f58` (2,921 bytes): `02_Digital_Inclusion/R7b/test_study.py` / `02_Digital_Inclusion/R7c/r7b_snapshot/test_study.py`
- `594f315bdeef` (188,641 bytes): `02_Digital_Inclusion/R7c/research/results/figures/01_annual_model_performance.png` / `docs/r7d/figures/01_annual_model_performance.png`
- `37d648d39457` (65,971 bytes): `02_Digital_Inclusion/R7c/research/results/figures/02_geographic_generalisation.png` / `docs/r7d/figures/02_geographic_generalisation.png`
- `4c98ae10041c` (61,300 bytes): `02_Digital_Inclusion/R7c/research/results/figures/03_clustered_uncertainty.png` / `docs/r7d/figures/03_clustered_uncertainty.png`
- `28306654e141` (63,820 bytes): `02_Digital_Inclusion/R7c/research/results/figures/04_country_year_heatmap.png` / `docs/r7d/figures/04_country_year_heatmap.png`
- `354c0f531ff3` (61,911 bytes): `02_Digital_Inclusion/R7c/research/results/figures/05_country_generalisation.png` / `docs/r7d/figures/05_country_generalisation.png`
- `e02e3e9e9a3e` (58,595 bytes): `02_Digital_Inclusion/R7c/research/results/figures/06_parameter_stability.png` / `docs/r7d/figures/06_parameter_stability.png`
- `a26a317bc432` (12,828 bytes): `02_Digital_Inclusion/R8_1/audit_r81.py` / `review_tools/bridgewell_r9/audit_r81.py`
- `b1fb3753437b` (6,498 bytes): `02_Digital_Inclusion/R8_1/build_r81.py` / `review_tools/bridgewell_r9/build_r81.py`
- `69da1c333b05` (1,013 bytes): `02_Digital_Inclusion/R8_1/test_r81.py` / `review_tools/bridgewell_r9/test_r81.py`
- `ef8eecce0c75` (196,530 bytes): `02_Digital_Inclusion/R9/figures/01_exceedance.png` / `docs/r9/figures/01_exceedance.png`
- `22fb3fd2ac72` (223,367 bytes): `02_Digital_Inclusion/R9/figures/02_asymmetric.png` / `docs/r9/figures/02_asymmetric.png`
- `75be32cc5e0f` (75,172 bytes): `02_Digital_Inclusion/R9/figures/03_threshold.png` / `docs/r9/figures/03_threshold.png`
- `83edc33526a3` (67,518 bytes): `02_Digital_Inclusion/R9/policy-dashboard.html` / `docs/r9/dashboard.html`
- `029471845661` (21,183 bytes): `02_Digital_Inclusion/R9/policy_audit.py` / `review_tools/bridgewell_r9/policy_audit.py`
- `b5b9bd5b5628` (1,765 bytes): `02_Digital_Inclusion/R9/test_dashboard.js` / `review_tools/bridgewell_r9/test_dashboard.js`
- `b8f2b0db9bf1` (524 bytes): `02_Digital_Inclusion/R9/test_policy_audit.py` / `review_tools/bridgewell_r9/test_policy_audit.py`
- `a107585336ed` (9,770 bytes): `02_Digital_Inclusion/R9_2/coverage_stress.py` / `review_tools/bridgewell_r9/coverage_stress.py`
- `20587a6a17ed` (856 bytes): `02_Digital_Inclusion/R9_2/test_coverage.py` / `review_tools/bridgewell_r9/test_coverage.py`
- `78136c1ac67b` (5,862 bytes): `03_Cybersecurity/R5b/hardened.py` / `03_Cybersecurity/R5c/reference_r5b.py`
- `e08b3c97f53b` (26 bytes): `06_Research_Programme/R7a_Manuscript/.gitattributes` / `docs/r8/.gitattributes`

## Policy for future releases

Link to the authoritative report instead of copying the prose into the root README. Use a new release folder only for materially changed code, datasets or results. Retain frozen copies only when reproducibility or site serving requires them. Use the catalogue status and links to distinguish current work from superseded work. Preserve historical versions by commit permalink.
