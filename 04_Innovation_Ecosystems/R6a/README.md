# Bridgewell Innovation — R6a
A modular exploratory Python work sample for evidence-aware ecosystem desk research and transparent constrained planning. Python 3.11+, standard library only for model and tests.

## Reproduce from this directory
```powershell
py -3.11 -B -m unittest discover -s tests -v
py -3.11 -B run_study.py --output results
py -3.11 -B build_dashboard.py --output ../../docs/innovation-ecosystem.html
node test_dashboard.js ../../docs/innovation-ecosystem.html
py -3.11 -B -m examples.basic
```
Node is optional and needed for cross-language parity. Optional Playwright/Chromium browser acceptance: `py -3.11 -B browser_acceptance.py ../../docs/innovation-ecosystem.html`. Do not treat skipped browser checks as passes.

For a package-style install, review repository licensing and local environment, then `python -m pip install .` (setuptools required). The module is not published to PyPI. No new license is asserted; confirm intellectual property and license before public redistribution beyond the repository owner's existing permissions.

## API
- `load_portfolio(path)`: strict schema and dependency validation.
- `enumerate_plans(data)`: all dependency-closed portfolios.
- `choose(plans, weights, budget, days, minimum=0, objective="low")`: deterministic optimum or None.
- `greedy(data, weights, budget, days, minimum=0)`: baseline.
- `read_rankings(path)`, `read_stakeholders(path)`: source-aware snapshots.

Example: see examples/basic.py. Data sources: data/SOURCES.md. Research protocol: PROTOCOL.md. Results: results/REPORT.md. Delivery planning: CONSULTANCY_TOOLKIT.md. Working manuscript: PAPER_DRAFT.md. All numerical comparisons about planning are synthetic. No client engagement, ITU endorsement or measured national innovation impact.

CI_TEMPLATE.yml is a proposed two-operating-system CI workflow, not active or executed. Owner review of action version pinning, permissions and licensing is required before enabling repository automation.
