# R5d | Calendar-based programme delivery scheduling

This original Bridgewell demonstration extends the fixed selected R5c portfolios into dates and specialist calendars. It does not modify the selected portfolio or estimate real cyber-risk reduction.

## Model and implementation
- Monday–Friday business-day calendar starting 11 January 2027; the date is an illustrative scenario, not a client schedule. No actual public holidays are asserted.
- One available specialist per governance, technical and coordination role per business day. Role absences are authored scenarios.
- Each activity is a positive-integer number of consecutive business-day slots, with inclusive release and finish constraints. All prerequisites must finish before the dependent activity starts.
- First attempt a deterministic earliest-start topological list schedule. On failure, select a ready activity having the fewest available starts and branch over each feasible start. An exact finite search is complete only if every remaining branch is exhausted; the explicit node limit can return unresolved.
- Necessary pruning: compute earliest and latest bounds in a relaxed problem (unassigned tasks may overlap one another). If the relaxed task window is impossible, no full schedule can exist. Role-specific interval work requirements cannot exceed free specialist-days. These rules remove infeasible branches without discarding a feasible assignment.
- No minimum-makespan claim, parallel staffing within the same role, preemptive activity, real holiday schedule, financial reallocation or portfolio reoptimization.
- Five-day extension is a separately labeled what-if; original evidence-review deadlines and observed fixture absences are preserved. It is not a minimum extension.

## Reproduce
From this directory: `py -3.11 -m unittest -v test_scheduler`, `py -3.11 stress.py --output <external results path>`, optional `node test_dashboard.js` for mocked DOM parity. The cumulative installer regenerates the R5b, R5c and R5d results, checks deterministic parity, and preserves previously verified releases.

## Acceptance and independent validation
Before any client use, obtain actual work calendars, role capacity, deadlines, permissions, stakeholder reviews, cost and dependency estimates. Perform field acceptance, sensitivity studies and independent validation. The public browser page contains 27 precomputed model scenarios; it is not a live scheduling system.

## Research record
The seeded software experiment compares list scheduling, bounded exhaustive feasibility search, and the same search with necessary pruning. Separate direct start-date enumeration verifies a small independent oracle set. Explicit infeasible and unresolved outcomes are preserved. No live cyber attacks or institution-specific assessments were performed.
