# R17 | Gender, race relations and inclusive development in CARICOM

Independent secondary-evidence audit and research note; **not peer reviewed or submitted**. The 15-member regional scope includes Montserrat. Results concern the selected R15/R16 transcriptions, not the full universe of Caribbean data.

- [Evidence audit and interpretation](RESEARCH_NOTE.md)
- [Follow-up study protocol](PROTOCOL.md)
- [Interactive evidence matrix](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r17/index.html)
- [Previous integrated observatory](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r16/index.html)

## Reproduce

From this directory: `python analysis.py --output results`, `python -m unittest -v`, `python build_dashboard.py`. Python 3.12 standard library; no downloaded models or external packages. Earlier input data remain unchanged. The input manifest records normalized UTF-8 text SHA-256 and the original repository commit. Source registers remain in R15 and R16. A value of 0 in the coverage matrix means a usable observation was **not identified in the selected inventory**, not zero deprivation. Numerical repeatability is not independent source verification.

Outputs: coverage.csv, paired_indicators.csv, summary.json. The HTML dashboard is built directly from these files. The table's sex-by-ethnicity conclusion is a manual audit of the particular source rows; it is not automated discovery of all data or an assertion that no such national tables exist.
