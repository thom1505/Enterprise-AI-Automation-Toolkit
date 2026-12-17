# Bridgewell research programme — Phase R1

This directory extends, rather than replaces, the working v0.2 dashboard. It contains an exploratory research benchmark, four consultancy work-sample plans and three synthetic analytics pilot modules. The Python engine remains lexical; no LLM or live agents are added. The public website is unchanged by this package.

Run from the repository root using Python 3.11+ (standard library only):

```powershell
py -3.11 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s 06_Research_Programme -p test_research.py -v
py -3.11 06_Research_Programme/run_research.py --out 06_Research_Programme/results_R1
```

Use a new output directory for subsequent runs. `corpus.json`, `questions.json`, `pilot_inputs.json` are invented data; `questions.json` includes visible author-draft reserved questions, so those are not independently held out. Read [protocol](PROTOCOL.md) and [delivery matrix](DELIVERY_MATRIX.md). The pilot prints a report and writes `REPORT.md`, `summary.json` and `query_results.csv` with input hashes. The existing public and local dashboards and runtime databases are not changed. Do not use real participant data in the public repository.
