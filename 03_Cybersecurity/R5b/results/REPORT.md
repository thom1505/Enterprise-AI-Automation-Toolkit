# R5b | Cybersecurity assessment stress test

All cases are authored or seeded synthetic software tests, not independent institutions.

- Malformed input probes: 22; R5a accepted 12; R5b accepted 0.
- 363 fixed-scenario capacity comparisons (three fixtures × 121 budgets).
- 10,000 randomized scenarios (180,000 scenario-control calculations).
- 200 independent exhaustive-subset oracle checks.
- Exact objective improved in 2,950 random scenarios, tied in 7,050, lower in 0.
- Mean objective gain: 1.238; maximum gain: 28.

| Fixture (24 days) | Greedy priority | Exact priority | Gain |
|---|---:|---:|---:|
| A | 42 | 49 | 7 |
| B | 57 | 57 | 0 |
| C | 26 | 29 | 3 |

Unknown evidence retains one-day reservation; exact 0/1 allocation maximizes the sum of the authored gap-priority points, then minimizes effort, then breaks ties by rank. Objective points do not measure real risk reduction. No dependencies, costs or actual effectiveness assessed.

The runtime.json records this environment only and is excluded from deterministic output parity.
