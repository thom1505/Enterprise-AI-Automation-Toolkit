# R10 validation receipt

Executed 18 December 2026 against the GitHub-published R9 source commit recorded in results/AUDIT.json.

| Check | Observed disposition |
|---|---|
| Frozen R8.1 output manifest hash and 10 file bytes/hashes | PASS |
| Raw Caribbean and Pacific file hashes, grids and values | PASS |
| Saved predictions, target reconstruction, matching, two fixed baselines | PASS, 3,344 repeated records |
| R8.1 aggregate metrics | PASS, 33 rows |
| R9 policy comparisons and cluster omissions | PASS, 396 + 65 rows |
| R9.2 country-weight, prior-band and scenario tables | PASS, 22 + 66 + 110 rows |
| New regret computation | PASS, 22 method/design rows |
| Standard library unit and negative tests | PASS, 16 tests |
| Node simulated DOM test, both published-page candidate and rebuilt generator output | PASS, 202 weight/design scenarios, 2,222 rendered score rows, 22 band filters per page |
| Manuscript static checks | PASS, unique heading/anchor IDs and seven present image files with alt text |
| Python syntax compilation | PASS |
| Local browser acceptance | NOT RUN: the system Chromium wrapper exists but its executable is absent; a portable acceptance script is supplied |
| Independent domain review, actual assistive technology and prospective evaluation | OUTSTANDING |

No original experimental outputs changed. The R10 audit checks the saved forecasts and reconstructed diagnostics, not all model-fitting or uncertainty computations. Those are separate R8.1 evidence. Real browser acceptance and venue review must not be inferred from the simulated DOM test.
