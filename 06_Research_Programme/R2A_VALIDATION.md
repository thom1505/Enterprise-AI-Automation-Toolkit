# R2a | Research laboratory and validation

17 December 2026. Exploratory synthetic development experiment; no independent validation or claim of operational delivery.

- Four baseline unit tests, five R1 tests, and five new threshold tests passed in the development environment. The threshold experiment uses 11 settings and the same 25 development questions; 15 reserved queries were not scored. See [report](results_R2a/REPORT.md) and [query-level data](results_R2a/threshold_queries.csv).
- The research lab embeds the calculated threshold summary from this Python run. The slider selects a precomputed result, not a live retrieval model. The other three modules compute from editable fictional inputs in JavaScript. These calculations do not create a country profile or real training impact evidence.
- Chromium/Playwright scripted checks at 390×844 and 1440×900 passed: threshold selection and JSON export; inclusion calculation, small-cell suppression and invalid numerator handling; cohort calculation and invalid score handling; ecosystem edge editing, density and JSON export; evidence navigation; no horizontal page overflow or JS errors during the tested interactions. Browser testing used content injection, not the GitHub Pages host. Real phone browsers, accessibility conformance, hosting and production security are not established.

## Reproduce

From repository root (Python 3.11+):

```
python -m unittest discover -s tests -v
python -m unittest discover -s 06_Research_Programme -p 'test_*.py' -v
python 06_Research_Programme/threshold_study.py --out runtime/repeat_R2a
```

Use a fresh output directory each run. For optional browser checks install Playwright in an isolated environment, run `python -m playwright install chromium`, then `python 06_Research_Programme/browser_lab_acceptance.py`. Set BRIDGEWELL_CHROMIUM to an installed Chromium executable if needed. Do not commit browser caches or runtime data. The HTML snapshot uses development-run source hashes; Windows line ending conversion can change byte hashes without changing numerical results.

## Next research and consulting gates

- Independently author and review new questions; do not score the existing reserved set as independent evidence.
- Add semantic retrieval and local/approved LLM with fixed model and claim-level support tests; no autonomous external actions.
- Acquire real public inclusion indicators with metadata, establish a country-specific innovation register and develop a reviewed cyber training curriculum and evaluation instruments. No fabricated stakeholder consultations or outcomes.
- Record actual client requirements and secure consent/ethics approval before human-subject or organizational evaluation. The conference manuscript should use research-in-progress if independent evaluation is unavailable.
