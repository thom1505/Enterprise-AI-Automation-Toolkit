# R5a | Cybersecurity programme readiness and delivery

Run with Python 3.11+ and no additional Python dependencies:

```powershell
py -3.11 -m unittest -v test_assessment
py -3.11 assessment.py --output results
py -3.11 build_dashboard.py --summary results/summary.json --output ../../docs/cybersecurity.html
```

Paths above assume execution from this directory and a repository layout. The release installer runs in a temporary workspace and verifies deterministic results before copying files.

- catalog.json: 18 original illustrative controls; NIST function and ITU pillar thematic labels
- scenarios.json: three fictional profiles (not field data)
- assessment.py: validation, evidence-aware gaps and capacity planning
- results: summary, action plan, report from executed fixture experiment
- PROTOCOL.md: methodology and independent validation design
- CONSULTANCY_TOOLKIT.md: proposed programme delivery artifacts and acceptance criteria
- dashboard_template.html and build_dashboard.py: reproducible static interactive page

The dashboard exposes only fictional evidence. Results are not an ITU GCI score, a NIST certification, actual organizational cyber posture or performance evaluation.
