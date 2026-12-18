# R7b: Historical digital inclusion and PyCaret

The scope is the annual World Bank WDI indicator IT.NET.USER.ZS (ITU provider), for 14 selected sovereign full CARICOM members. The 2000–2024 source panel is retained exactly; valid target years start in 2003. The results are retrospective one-step estimates using revised observations, not future or as-of-vintage forecasts.

Read [the protocol](PROTOCOL.md) before running. The [research appendix](results/REPORT.md), CSV predictions, frozen data, metrics, figures and environment manifest are produced only by a successful live run and its exact replay.

## Reproduction

Use an isolated Python 3.11 environment. Install `requirements.txt`, run `python -m pip check` and `python -B -m unittest -v test_study`. From this directory:

```powershell
python -B -m bridgewell_ml.study --out C:\path\to\new-results
python -B -m bridgewell_ml.study --out C:\path\to\replay --replay C:\path\to\new-results
python -B -m bridgewell_ml.report --out C:\path\to\new-results --page C:\path\to\pycaret-study.html
```

All out paths must initially be absent. Preserve archive folders. The supplied Windows installer automates the procedure, validates the staged bytes, and only publishes after the live run and numerical replay pass. A network failure, insufficient panel, dependency problem or numerical discrepancy blocks publication. Synthetic tests do not create publishable research results.

This is a work sample for analytical consultancy; not an ITU commission or evidence of measured programme impact.
