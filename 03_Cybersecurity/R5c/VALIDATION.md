# R5c development validation

- Python 3.12.16 on Linux: 18 new unit tests passed.
- 2,000 seeded synthetic comparisons, 36,000 fixture control records, 150 independent exhaustive subset checks and 18 controlled malformed-constraint rejections. All 2,000 selected R5c portfolios feasible; objective never lower than the feasible heuristic.
- Deliberate full task boundary: 262,144 feasible subsets (18 independent tasks, nonbinding ceilings); 524,287 search nodes; all 18 selected. This is exhaustive enumeration, not 262,144 real institutions.
- 9 exact preset results in the generated dashboard; Node mocked-DOM test verified all nine, embedded JSON parity, table counts, CSV row counts and formula guarding.
- R5a and R5b regression and deterministic output replay included in cumulative installer. Runtime measurements are machine-specific.
- Windows PowerShell execution and full browser interaction/accessibility not verified in this development environment.
- No field observations, security exploits, scan traffic, real client records, national index score, real project budget or measured risk reduction used or claimed.
