# R5d validation

Development execution: Python 3.12.16 Linux. 20 new unit tests, 1,500 randomized calendars, 150 independent exhaustive-start comparisons and 18 malformed-input probes passed. Pruned and unpruned search statuses never contradicted one another on resolved cases. Direct independent verification checked all returned schedules.

The maximum 18-task case used three separate roles and finished in six business days. The deliberately one-node search returned SEARCH_LIMIT and did not report infeasibility. The original 27 precomputed calendar cases have 18 feasible and nine proven infeasible schedules. Five of the nine became feasible with a five-business-day extension.

Node mocked-DOM tests exercised all 27 cases and nine extension alternatives, embedded data parity, CSV row counts and export blocking for non-feasible cases. Actual browser rendering/accessibility, Windows execution and deployment still need verification. No production or empirical client outcome claim is made.
