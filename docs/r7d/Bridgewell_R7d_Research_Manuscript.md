# Beyond Machine Learning: Temporal Robustness and Geographic Generalisation of Internet Adoption Estimation in Caribbean Economies

Bridgewell Advisory Ltd. | R7d research manuscript

**Status: Draft for scientific and publication review**

## Abstract

This study evaluates whether machine learning improves
retrospective one-year-ahead internet adoption estimation
across 14 Caribbean economies. World Bank observations
cover 2000-2024, with evaluation conducted over 2016-2024.

Five methods were compared using nine expanding-window
experiments and 117 country-year geographic holdouts.

Linear drift achieved the lowest mean absolute error
(1.4048 percentage points), improving upon persistence
by 45.84%. Fixed ridge regression achieved
the lowest root mean squared error.

Random forest MAE increased by 32.59% when
target countries were excluded from pooled training.
Crossed country-year bootstrap intervals included zero
for the primary ridge-versus-drift contrast.

Eight numerical output files and six scientific figures
were reproduced exactly within the same software
environment.

## 1. Introduction

AI adoption is increasingly relevant to public-sector
digital transformation and international development.
However, technological sophistication alone does not
establish analytical value.

This research examines whether pooled machine learning
models improve upon transparent conventional estimation
methods. It extends the earlier R7b PyCaret benchmark
through temporal validation, geographic holdout testing
and paired clustered uncertainty analysis.

The investigation is exploratory rather than an
independent confirmatory experiment.

## 2. Data and research scope

The empirical source is World Bank World Development
Indicators, indicator IT.NET.USER.ZS, individuals using
the Internet as a percentage of population.

The frozen dataset covers 14 sovereign CARICOM members
and 25 annual observation years. It contains 350
country-year grid records and 295 eligible modelling
rows after applying the three-lag completeness rule.

Evaluation uses 117 eligible country-year observations
from 2016-2024 under each validation design.

Internet use is a specific connectivity indicator,
not a comprehensive measurement of digital inclusion.

## 3. Estimation methods

Persistence uses the previous observed value.

Linear drift extrapolates the change between the
two preceding observations.

Fixed ridge uses alpha = 1.

Random forest uses 128 trees, maximum depth 5 and
minimum leaf size 3.

Nested ridge selects alpha from 0.01, 0.1, 1, 10 and
100 using earlier temporal validation windows.

Machine learning features comprise target year and
three historical lags. Predictions are bounded between
zero and 100 percent. Country identity is not a
predictor.

R7c uses scikit-learn estimators directly rather than
the R7b PyCaret orchestration layer.

## 4. Temporal and geographic validation

The expanding-window design fits models using target
years preceding each outer evaluation year.

The geographic design additionally excludes the target
country from model fitting and nested parameter
selection.

Historical observations from the target country remain
available as prediction features. This is therefore
transferability testing, not zero-data forecasting.

All methods are compared using the same eligible
country-year observations.

## 5. Statistical uncertainty

The primary contrast is fixed ridge MAE minus linear
drift MAE. Positive values favour linear drift.

Paired percentile bootstrap intervals are calculated
using country, year and crossed country-year resampling.

Each interval uses 10,000 draws. There are 24 intervals
across two validation designs and four model contrasts.

These intervals condition on the saved predictions.
They do not fully represent model-training uncertainty.
The small number of country and year clusters limits
the strength of inferential conclusions.

## 6. Principal empirical findings

Linear drift reduced MAE by 45.84% relative
to persistence. Fixed ridge reduced MAE by
30.57% relative to persistence.

Although ridge had higher MAE than drift, its rolling
RMSE was 8.55% lower.

Geographic exclusion increased fixed ridge MAE by
3.19% and random forest MAE by
32.59%.

Nested ridge did not outperform fixed ridge on aggregate
MAE under either validation design.

The crossed-cluster intervals for ridge minus drift
included zero. Consequently, the observed MAE advantage
of linear drift should not be described as unconditional
statistical superiority.

### Model performance

| design | method | n | mae | rmse | bias | macro_country_mae |
| --- | --- | --- | --- | --- | --- | --- |
| loco | Linear drift | 117 | 1.4048 | 2.5341 | 0.0665 | 1.3977 |
| loco | Fixed ridge | 117 | 1.8581 | 2.3665 | 0.4619 | 1.8228 |
| loco | Nested ridge | 117 | 1.8817 | 2.4009 | 0.4668 | 1.8441 |
| loco | Persistence | 117 | 2.5936 | 3.6836 | -2.5257 | 2.6541 |
| loco | Random forest | 117 | 3.2165 | 4.9532 | -0.7157 | 3.1165 |
| rolling | Linear drift | 117 | 1.4048 | 2.5341 | 0.0665 | 1.3977 |
| rolling | Fixed ridge | 117 | 1.8007 | 2.3175 | 0.3942 | 1.7691 |
| rolling | Nested ridge | 117 | 1.8227 | 2.35 | 0.3999 | 1.7883 |
| rolling | Random forest | 117 | 2.426 | 3.3667 | -0.4247 | 2.373 |
| rolling | Persistence | 117 | 2.5936 | 3.6836 | -2.5257 | 2.6541 |

### Primary uncertainty analysis

| design | cluster | point_difference | lower_95 | upper_95 |
| --- | --- | --- | --- | --- |
| rolling | country | 0.3959 | 0.0841 | 0.7567 |
| rolling | year | 0.3959 | 0.1675 | 0.6292 |
| rolling | crossed | 0.3959 | -0.1003 | 0.8569 |
| loco | country | 0.4533 | 0.0844 | 0.906 |
| loco | year | 0.4533 | 0.2194 | 0.6977 |
| loco | crossed | 0.4533 | -0.085 | 0.9924 |

### Scientific figures

#### Annual model performance

![Annual model performance](figures/01_annual_model_performance.png)

Compare MAE across the nine outer evaluation years. This figure reveals temporal variability that pooled performance metrics can conceal.

#### Geographic generalisation

![Geographic generalisation](figures/02_geographic_generalisation.png)

Compare pooled temporal evaluation with country holdout evaluation. Random forest MAE increased by 32.59%, while fixed ridge increased by 3.19%.

#### Clustered uncertainty

![Clustered uncertainty](figures/03_clustered_uncertainty.png)

Positive ridge-minus-drift differences favour drift. Crossed country-year intervals include zero, limiting claims of statistical superiority.

#### Country-year error differences

![Country-year error differences](figures/04_country_year_heatmap.png)

The heatmap displays variation in paired absolute errors across countries and evaluation years. Positive differences favour drift; negative differences favour ridge.

#### Country-specific transferability

![Country-specific transferability](figures/05_country_generalisation.png)

This figure compares ridge and drift MAE for countries excluded from pooled model training. It helps identify where aggregate rankings may not reflect local accuracy.

#### Nested parameter selection

![Nested parameter selection](figures/06_parameter_stability.png)

The selected ridge penalty is shown for each outer evaluation year. Nested tuning did not improve pooled MAE relative to fixed ridge in this experiment.

## 7. Implications for international development

Governments and development organisations should compare
AI systems with transparent conventional alternatives
before selecting an analytical solution.

Model selection should reflect the operational loss
function, geographic transferability, available data,
maintenance requirements and uncertainty.

The findings support benchmarking and validation as
components of responsible AI investment. They do not
establish the financial return of any specific AI
investment or demonstrate actual programme outcomes.

## 8. Comparative literature

A formal comparison with Southeast Asian research is
planned. The original publication and its methodology
must be independently verified before comparative
statistics are incorporated.

No external regional replication or novelty claim
is made in this manuscript.

## 9. Limitations

The study uses latest-revised historical data rather
than historical release vintages.

Evaluation is rolling one-year-ahead retrospective
estimation, not fixed-origin multiyear forecasting.

Complete-case eligibility may introduce selection bias.

Bootstrap intervals condition on fixed predictions.
Country and year cluster counts are limited.

R7b outcomes were known before R7c was designed.

The results do not establish causality, universal
digital inclusion, or production-system readiness.

## 10. Computational reproducibility

A separate output audit reconstructed ten model
performance summaries and 24 bootstrap intervals.

Full same-environment replay reproduced 1,170
prediction records, 240,000 bootstrap draws and
eight numerical CSV files byte for byte.

All six scientific figures were reproduced with
identical pixels and file bytes.

Independent external replication and cross-platform
validation remain outstanding.

## 11. Conclusion

Linear drift provides the strongest observed average
absolute accuracy in this dataset, while fixed ridge
provides the strongest root mean squared accuracy.

The results demonstrate the importance of conventional
benchmarks, explicit loss functions, temporal validation,
geographic testing and uncertainty assessment.

The research supports evidence-based selection of
analytical methods rather than automatic preference
for machine learning.

## References and research evidence

- World Bank, World Development Indicators, IT.NET.USER.ZS: https://data.worldbank.org/indicator/IT.NET.USER.ZS

- Bridgewell R7b and R7c frozen research outputs.

- R7c computational output and replay audit reports.

- External comparative literature: verification pending.