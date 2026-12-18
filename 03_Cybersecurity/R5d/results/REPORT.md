# R5d | Calendar-based programme scheduling

Synthetic software validation only; no real project scheduling data.

- 1,500 seeded calendars; topological list heuristic found 397 feasible schedules.
- Bounded R5d planner found 468 verified feasible schedules, including 71 recovered list failures; 1,032 definitively infeasible under the model and 0 unresolved.
- Necessary time-window and specialist-capacity pruning reduced randomized unresolved cases from 6 to 0; maximum observed search nodes from 3,000 to 12.
- 150 independent exhaustive-start oracle cases agreed; 18 malformed calendar/task probes rejected.
- 18-task boundary: verified 6-business-day schedule using three roles. Deliberate one-node cutoff correctly reported unresolved, not infeasible.
- 27 precomputed R5c portfolio/calendar variants: 18 feasible, 9 infeasible, 0 unresolved.
- A separately labeled five-business-day extension, retaining evidence-review deadlines and recorded absences, made 5 of the non-feasible fixed variants feasible. This is not a minimum-extension result.

## Standard capacity preset

| Scenario | Calendar condition | Outcome | Completion business days |
|---|---|---|---:|
| A | Normal | FEASIBLE | 10 |
| A | Compressed deadline | FEASIBLE | 10 |
| A | Technical absence | FEASIBLE | 12 |
| B | Normal | FEASIBLE | 10 |
| B | Compressed deadline | FEASIBLE | 10 |
| B | Technical absence | FEASIBLE | 12 |
| C | Normal | FEASIBLE | 9 |
| C | Compressed deadline | FEASIBLE | 9 |
| C | Technical absence | FEASIBLE | 16 |

R5c selected portfolios are fixed and never silently reduced. One specialist per role works at most one task per business day; weekends are excluded. Role-specific absences can interrupt availability, and each task requires consecutive business-day slots. All assigned dependencies finish before the successor starts. Unknown-review evidence policy is inherited from R5c.

The search proves infeasibility only when all branches are exhausted; a node-limit cutoff is unresolved. A verified feasible schedule need not be minimum makespan. Calendar dates, durations, staffing and deadlines are illustrative only. No actual holidays, production deployment or client effectiveness tested.
