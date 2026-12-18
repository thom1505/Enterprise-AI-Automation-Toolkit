# R4a validation record — 17 December 2026
Development environment: Linux, Python 3.12.16; Python analytical code uses standard library only; intended Windows runtime Python 3.11+.

| Check | Outcome |
|---|---|
| World Bank public display and underlying ITU attribution | Source consulted via web retrieval; 14 latest observations transcribed, 13 in 2024 |
| Snapshot schema, geography, bounds, missingness, threshold sensitivity | PASS |
| API parsing, duplicate/invalid records, missing vs. zero, same-year paired gaps | PASS using controlled software test fixtures; not an observed API run |
| Python unittest suite | 18/18 passed in development environment |
| Frozen report and summary regeneration | PASS, byte-for-byte on Linux |
| Dashboard regeneration | PASS, byte-for-byte on Linux |
| Static HTML checks | PASS: 13 comparison rows, unique IDs, label association |
| JavaScript scenario logic | PASS: all four thresholds checked with simulated DOM; not actual browser interaction |
| Browser acceptance / mobile rendering / download | NOT EXECUTED successfully: Chromium executable missing from environment. Included optional browser acceptance harness for local validation |
| Live World Bank API acquisition | NOT EXECUTED; API endpoint was unavailable via retrieval environment. Run locally if permitted |
| Windows installer / Git publication / website deployment | NOT EXECUTED in development environment; run locally, inspect final output |
| User accessibility, consultation, training, production effectiveness | NOT VALIDATED |

No invented client outcomes. Scenario thresholds are illustrative; data source and precision documented in data/SOURCES.md. The snapshot digest in summary.json is SHA-256 of UTF-8 decoded text with universal line ending normalization to LF, allowing Windows and Linux parity.
