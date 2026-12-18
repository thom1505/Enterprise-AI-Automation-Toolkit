# R5b | Cybersecurity assessment hardening and optimization

This release preserves the R5a catalog, fictional observations and scoring logic. It adds strict input validation and a bounded exact 0/1 knapsack planner after reserving one person-day for each unknown item. The objective is the sum of authored ordinal gap × impact points, not measured risk reduction. Equal-scoring solutions minimize allocated effort and favor earlier-ranked items. This is a capacity allocation model, not a complete implementation schedule: dependencies, resource skills, costs, approvals and delivery outcomes are not modeled.

## Reproduce
From this directory, with R5a present as a sibling:
- `py -3.11 -m unittest -v test_hardened`
- `py -3.11 stress.py --output results_replay` (use an external output directory in a clean Git workflow)
- `node test_dashboard.js` (optional Node.js; mocked DOM, not a full browser test)

Results under results/ contain a deterministic report, summary, malformed input outcomes, capacity sweep, and browser parity vectors. runtime.json contains a measurement on the development environment; it will vary by machine. The original R5a release remains accessible at docs/cybersecurity.html.

## Scope
Software stress test only; seeded randomized fixture cases are not independent institutions, real incidents, attack simulations, traffic/load tests or a NIST/ITU certification. No secret or live system input used. For the consultancy delivery methodology see ../R5a/CONSULTANCY_TOOLKIT.md. Independent client validation and real evidence handling remain outstanding.
