# R5c | Constraint-aware robust programme planning

Synthetic software experiment; no institutional or attack data.

- 2,000 seeded scenarios (36,000 authored scenario-control records); all 2,000 R5c plans feasible.
- R5b day-only baseline violated at least one additional modeled constraint in 1,703 cases; 297 feasible. Constraint model was absent in R5b, not an R5b correctness failure.
- Exact planner improved substantive lexicographic objective over the feasible heuristic in 215 cases; tied in 1,785; never lower.
- Among 1,999 cases with equal primary evidence-review objectives, the exact planner increased worst-profile utility in 207.
- 1 cases improved the primary evidence-review objective. Utility comparisons across unequal review objectives are not interpreted as improvement.
- 18 malformed constraint probes rejected; 150 independent exhaustive subset oracle checks matched.
- Full boundary: 262,144 feasible portfolios (18 independent tasks), 524,287 search nodes; all tasks selected.

## Standard planning preset (24 days)

| Synthetic scenario | Days used | Illustrative USD used | Reviews | Worst-profile utility points | Day-only R5b feasible? |
|---|---:|---:|---:|---:|---|
| A | 21 | 11300 | 3 | 15.8 | No |
| B | 22 | 11950 | 4 | 26.6 | No |
| C | 23 | 12850 | 0 | 19.4 | No |

Objective: first maximize evidence review impact and count, then maximize the minimum of three authored utility totals, then nominal utility, then minimize cost and effort, then deterministic rank. Unknown evidence cannot satisfy a gap prerequisite. Financial estimates and stress-profile factors are design assumptions, not empirical costs or risks. Sequential dependency order is not a calendar schedule.

Runtime measurements vary by computer and do not participate in deterministic parity.
