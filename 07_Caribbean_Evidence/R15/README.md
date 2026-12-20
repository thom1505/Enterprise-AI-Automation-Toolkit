# R15 — Gender, development and race relations

A single Caribbean evidence observatory combining gender development, economic opportunity, national ethnic composition, socioeconomic disparities and reported discrimination. Independent Bridgewell research, not a UN or national statistical office product.

- [Research report](REPORT.md)
- [Prospective validation protocol](RESEARCH_PROTOCOL.md)
- [Official source register](data/sources.json)
- [Country-level derived indicators](results/country_gaps.csv)
- [National diagnostics](results/local_diagnostics.csv)
- [Interactive dashboard](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r15/)

## Scope and execution

15 CARICOM members, including Montserrat; 11 gender-income pairs; 45 national evidence observations in four countries. Data are manually transcribed from indexed official tables, with explicit missing values, source notes, reference years and denominators. Neither original PDFs nor microdata are redistributed.

Python 3.10+ (standard library) and Node.js for the simulated DOM test. From the repository root:

```powershell
Set-Location 07_Caribbean_Evidence/R15
python -m unittest -v test_research
python research.py
python build_dashboard.py
node test_dashboard.js ../../docs/r15/index.html
```

Use pinned data to reproduce the release. Do not replace historic values with new editions without retaining the original vintage and reviewing changes. Missing data are not zeros. GDI and GII are distinct measures; they have different reference years here. Bahamas GII/LFPR is held from screening pending source clarification. Source transcriptions need independent human verification, and the site is not a measured implementation outcome. No individual-level race or sex classification, inferred protected attributes, or causal claims.
