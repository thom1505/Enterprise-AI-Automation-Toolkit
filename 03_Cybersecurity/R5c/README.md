# R5c | Constraint-aware cybersecurity delivery planning

Original Bridgewell synthetic research model. R5a's evidence-aware 18-control rubric and R5b's strict validation are preserved; reference_r5b.py is the unchanged R5b source used to benchmark the day-only allocation.

## Decision model
- Total consultant person-days, separate financial ceiling and three specialist-group person-day capacities.
- An authored directed acyclic graph of prerequisites. A known target-met control satisfies its own prerequisite; a review of unknown evidence does not. Unknown prerequisite blockage propagates to downstream remediation. Reassess after reviews.
- Role assignment, assumed daily costs (governance USD 500, technical USD 650, coordination USD 400) and an additional USD 100 per remediation action. These are illustrative assumptions, not actual costs, benchmarks or consultant quotations.
- Three authored utility profiles: nominal, technical-delivery stress, coordination-delivery stress. Gap×impact is multiplied by integer tenths factors (governance 10/9/7, technical 10/5/9, coordination 10/9/5). No probabilities or measured causal risk reductions are claimed.
- Lexicographic objective: maximize summed review impact, then review count, then worst-profile total utility, then nominal utility, then minimize cost, then days, then deterministic topological-ID mask.
- Exact enumeration of feasible dependency-closed subsets, bounded to 18 tasks. This is a portfolio selection with sequential prerequisite order, not a full calendar, real resource scheduling or production deployment.

## Reproduction
From this directory in the repository, use Python 3.11+:
- `py -3.11 -m unittest -v test_planner`
- `py -3.11 stress.py --output <new external results directory>`
- `node test_dashboard.js` (optional Node.js; mocked DOM, not a real browser)

The public dashboard contains nine precomputed plans, not a live optimization service. It exports a synthetic dependency-ordered work register. The R5b comparison audits the original day-only plan against the new constraints; an infeasible result under R5c assumptions is not a defect in R5b's narrower problem.

## Consultancy application
Use authorized client evidence, stakeholder-approved dependencies, actual cost quotations, real staffing availability and agreed uncertainty assumptions before operational use. Re-review unknowns and test prerequisites before implementing downstream actions. Obtain programme-manager approval and maintain an action register, procurement and risk controls. Independently validate model usefulness before asserting operational effectiveness. Full browser accessibility testing, field validation and external assessment remain outstanding.
