# R5b validation record

Baseline source assessment.py, catalog.json, scenarios.json and docs/cybersecurity.html matched Git blob IDs from R5a commit e40f4a4f75970a0b9bc4d13a1e0ae4e8a885139e.

- 14 R5b unit tests passed (Python 3.12.16, Linux).
- 22 predefined malformed probes: 12 accepted by R5a, zero accepted by R5b. All R5b failures were controlled ValueErrors.
- 10,000 seeded comparisons, 180,000 scenario-control calculations, 200 exhaustive subset oracle cases and 363 fixed-scenario budget evaluations passed. Capacity, uniqueness, plan partition, evidence reservation and objective non-inferiority checked. Randomized generator uses authored ranges; this is not a representative population sample.
- All 363 JavaScript plan vectors matched Python under a Node mocked-DOM test. Invalid budget, search, filter and spreadsheet formula guard checked.
- Full browser interaction, accessibility audit, Windows installation and external deployment were not verified in the development environment.
- No external cyber attacks, security scans, production load, actual threat reduction or real clients involved.
