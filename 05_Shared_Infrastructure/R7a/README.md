# Bridgewell Core R7a — Integrated research execution
R7a provides a reusable integration layer over the existing R1/R3b/R4a/R5d/R6a modules. It runs a public-data/synthetic demonstration, builds a sealed research packet, generates a multi-workstream proposed task calendar and includes a separate local demo review gate. It does not replace the individual packages, generate LLM answers, perform live WDI collection, or perform actual consultancy work.

## Quick start
From repository root (Python 3.11+; standard library, Node optional):
```powershell
Set-Location 05_Shared_Infrastructure/R7a
py -3.11 -B -m unittest discover -s tests -v
py -3.11 -B run_mission.py run --repo ../.. --out "$HOME/Documents/Bridgewell_Research_Archive/R7a_example"
py -3.11 -B run_mission.py verify --bundle "$HOME/Documents/Bridgewell_Research_Archive/R7a_example"
```
Choose a new output path every time. The command copies only 19 pinned files from the repository into a temporary isolated source snapshot after verifying LF-normalized SHA256 hashes. Changes to source require explicit pin review. During integration, historical R2c neural results are read but not re-executed; R1 BM25 and other standard-library computations actually execute.

The frozen sample publication packet is in results/. Run the browser check only if Playwright and a functioning Chromium installation exist. Node mock-DOM checks:
`node test_dashboard.js ../../docs/integrated-research.html`

## API and packet
- `bridgewell_core.mission.run(repo, config, out)`: execute, validate, seal and return manifest SHA256.
- `bridgewell_core.integrity.verify(bundle, expected)`: verify exact inventory and bytes; expected digest should be retained independently.
- `review(bundle, record, reviewer, decision, reason)`: distinct reviewer identifier; approval only for complete demonstration.
- `release(bundle, record, out, expected)`: local export, only current approved demo digest and feasible model. Review identifiers are not authenticated; no electronic signature, external access, tamper-proof security, or client authorization.
- `run_mission.py --help`: command line.

## Source and evidence classes
Pinned repository input commit: 3250bab093a4d97bda3cc1c85c355388e11f8cd1. Sources are public-data snapshots or synthetic modules from the user's repository. Source indexes and row-level scope/boundaries in evidence.json. The four classes are fresh synthetic replay, published descriptive data, archived synthetic result, proposed plan. No overall readiness score.

## Workflow
Use data/mission.json as a demonstration only. Country must be one of the three co-observed snapshot countries TTO/JAM/BRB; stakeholder register remains Trinidad and Tobago. All four workstreams and mandatory gate dependencies remain required. No private/client data. Calendar one specialist by role, weekdays only, 60-day maximum, 18-task maximum, 5,000-node search cap. SEARCH_LIMIT means unresolved, not infeasible.

The developer test suite uses fixture reviewer strings only. Dashboard evidence export is explicitly unreviewed. Real reviewed deliverables require separately authenticated acceptance processes, data protection, stakeholder validation and client authority.

## Research
See RESEARCH_PROTOCOL.md, PAPER_OUTLINE.md, validation/integrity_stress.json and VALIDATION.md. The package is a source-level prototype, not PyPI-distributed; licensing and individual authorship must be confirmed before formal publication. CI_TEMPLATE.yml is a proposed workflow, not active.
