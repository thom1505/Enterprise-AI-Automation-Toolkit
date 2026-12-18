# R7b | Historical digital inclusion: PyCaret research appendix

**Exploratory retrospective evaluation; not a future forecast**

[PDF research appendix](R7b_Research_Appendix.pdf)

## Objective and methods

Compare persistence, linear drift, ridge and random forest for one-year-ahead country internet-use estimates. Data: World Bank WDI IT.NET.USER.ZS, ITU provider; 14 sovereign CARICOM members, 2000–2024. Training targets 2003–2018; validation 2019–2021, test 2022–2024. All four numeric predictors derive from the target year and prior three consecutive observed years. Only validation chooses the ML model; fixed parameters and seed. The PyCaret experiment includes only the current training window; its internal scores are discarded. Finalization fits on all eligible training rows. Predictions are bounded to 0–100 for all methods; primary metric is pooled MAE (pp), with equal-country MAE sensitivity.

Source retrieval: 2026-12-18T12:27:11.427900+00:00; raw SHA-256: `bdb516c37bed7739b2c80e810bc8bdd897dc732fe74d5f9ca2f25fdc25dbc0dc`. [WDI source](https://api.worldbank.org/v2/country/ATG;BHS;BRB;BLZ;DMA;GRD;GUY;HTI;JAM;KNA;LCA;VCT;SUR;TTO/indicator/IT.NET.USER.ZS?source=2&date=2000:2024&format=json&per_page=1000&footnote=y) and [PyCaret regression documentation](https://pycaret.readthedocs.io/en/latest/api/regression.html).

## Eligible rows

| Split | Rows | Countries | Target years |
|---|---:|---:|---|
| train | 219 | 14 | 2003–2018 |
| validation | 37 | 13 | 2019–2021 |
| test | 39 | 13 | 2022–2024 |

## Results

Validation-selected ML: **Ridge regression**. Validation-selected best overall: **Linear drift**.

### Validation

| Model | N | MAE (pp) | RMSE (pp) | Bias (pp) | Equal-country MAE (pp) | Clipped |
|---|---:|---:|---:|---:|---:|---:|
| Persistence | 37 | 3.165 | 4.041 | -3.092 | 3.358 | 0 |
| Linear drift | 37 | 1.292 | 2.497 | +0.154 | 1.265 | 0 |
| Ridge regression | 37 | 1.830 | 2.091 | +0.263 | 1.858 | 0 |
| Random forest | 37 | 2.771 | 4.517 | -1.929 | 2.630 | 0 |

### Test

| Model | N | MAE (pp) | RMSE (pp) | Bias (pp) | Equal-country MAE (pp) | Clipped |
|---|---:|---:|---:|---:|---:|---:|
| Persistence | 39 | 1.613 | 2.590 | -1.546 | 1.613 | 0 |
| Linear drift | 39 | 1.505 | 2.577 | +0.564 | 1.505 | 0 |
| Ridge regression | 39 | 1.941 | 2.382 | +1.335 | 1.941 | 0 |

## Interpretation

The validation-selected Ridge regression had test MAE 1.941 pp; persistence had 1.613 pp and drift had 1.505 pp. ML minus persistence = +0.328 pp (higher error). This is a descriptive held-out comparison, not proof of general superiority.

## Figures

![Figure 1. Model selection and final test MAE. Only the chosen ML model is evaluated in the final test alongside both baselines.](figures/01_model_mae.png)

Figure 1. Model selection and final test MAE. Only the chosen ML model is evaluated in the final test alongside both baselines.

![Figure 2. Observed versus estimated final-test values. The diagonal denotes exact agreement.](figures/02_observed_estimated.png)

Figure 2. Observed versus estimated final-test values. The diagonal denotes exact agreement.

![Figure 3. Country-level test errors; coverage varies and individual countries may have very few observations.](figures/03_country_errors.png)

Figure 3. Country-level test errors; coverage varies and individual countries may have very few observations.

![Figure 4. Observed data availability (raw source, not eligible lagged rows). No interpolation or zero imputation.](figures/04_availability.png)

Figure 4. Observed data availability (raw source, not eligible lagged rows). No interpolation or zero imputation.

![Figure 5. Mean signed error for each of the three held-out target years. Positive = overestimate.](figures/05_year_bias.png)

Figure 5. Mean signed error for each of the three held-out target years. Positive = overestimate.

## Limitations and delivery relevance

Latest-revised WDI series, not historical as-published vintages. Rolling one-step estimates may use preceding held-out-year observations once available; no multi-year forecast. Complete-case selection can bias coverage. Country observations are dependent; no inferential significance or causal claim. No independently assessed digital skills, accessibility, service quality, subgroup equity or programme outcomes. A low benchmark error is not an impact assessment. Use as an analytical planning demonstration with validated local needs assessment.

All model predictions, coverage, raw response and environment versions are included. Replaying the frozen data must reproduce the same numerical files before publication.
