# R11 validation record

- **42 automated unit tests:** pass in development environment; see results/UNIT_TESTS.log.
- Synthetic workflow: 12 frozen predictions; 4/6 eligible forecast countries; 3/6 scored; 2 matched countries with revisions; 50% scoring coverage vs illustrative 70% minimum (INSUFFICIENT).
- Frozen source bytes, hashes, protocol, eligibility and forecasts reconstructed; score inventory and all computed output bytes replayed against the frozen manifest: PASS.
- Preserved missingness and calendar-time availability; rejected duplicate, malformed, out-of-scope, premature, altered and stale evidence as appropriate.
- No future real outcomes, independent human/source review, or authenticated external registration. No inference that the fictional best method performs well in real deployment.
- Unit tests are test cases, not independent empirical country-year observations.

- Node dashboard test: embedded evidence parity and first/latest/first vintage interactions passed. Local Chromium unavailable, so the optional Playwright viewport test was not run.
