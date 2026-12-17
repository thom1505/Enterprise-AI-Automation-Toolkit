# R2b validation record

17 December 2026. Development environment: Python 3.13, NumPy 2.3.5. Baseline 4 tests and research 16 tests passed (including 6 new retrieval tests). BM25 top-three parity against R1 verified on the 25 development queries for both ungated and 0.5 coverage configurations. The 200 evaluation rows contain development query IDs only. No pretrained embedding model was executed. The browser page passed Chromium scripted metric selection, JSON export, page overflow and JavaScript exception checks at 390 × 844 and 1440 × 900 using page.set_content. This is not a live website deployment check or an accessibility certification. Windows installer execution and public deployment remain unverified.

Reproduce using the installer or from the root with NumPy 2.3.5 in an isolated environment:

```
python -m unittest discover -s tests -v
python -m unittest discover -s 06_Research_Programme -p 'test_*.py' -v
python 06_Research_Programme/semantic_study.py --out runtime/repeat_R2b
```

Use a new output directory. The installer compares metrics and ordered per-query outputs to the included development run; any disagreement stops publication for review. No modification to the existing runtime backend or R2a data. The browser comparison page displays precomputed results. Optional browser reproduction: install Playwright and its Chromium in a separate test environment, then run `python 06_Research_Programme/browser_r2b_acceptance.py`.
