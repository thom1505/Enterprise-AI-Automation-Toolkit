# Forecast reliability for digital public-policy monitoring

**Reviewer supplement | R9 exploratory operational-loss analysis**

This supplement examines previously evaluated out-of-sample forecasts. It neither fits nor selects new predictive models. All cost ratios and cutoffs are illustrative post-hoc diagnostics, not official policy targets, institutional preferences, or pre-registered hypotheses. National internet-use rates do not capture affordability, disability inclusion, skills, service quality or equity.

## Research scope

The archived benchmark contains 3,344 repeated model-design prediction records. The Caribbean analysis uses 117 distinct country-year targets per design. The audited geographic transfer archive adds 70 Pacific targets from the same WDI/ITU provider.

## 1. How often are forecasts materially wrong?

An absolute-error exceedance is counted only when error is strictly greater than a tolerance. A value equal to the tolerance does not exceed it. Each denominator is the number of matched eligible country-years, not the number of repeated predictions.

| Design | Method | n | >1 pp | >2 pp | >5 pp | >10 pp |
| --- | --- | --- | --- | --- | --- | --- |
| Caribbean rolling origin | Local drift | 117 | 40 (34.2%) | 27 (23.1%) | 11 (9.4%) | 1 (0.9%) |
| Caribbean rolling origin | Fixed damped drift | 117 | 58 (49.6%) | 36 (30.8%) | 7 (6.0%) | 0 (0.0%) |
| Caribbean rolling origin | Fixed ridge | 117 | 87 (74.4%) | 34 (29.1%) | 6 (5.1%) | 0 (0.0%) |
| Caribbean rolling origin | Persistence | 117 | 64 (54.7%) | 56 (47.9%) | 21 (17.9%) | 2 (1.7%) |
| Caribbean rolling origin | Fixed forest | 117 | 86 (73.5%) | 50 (42.7%) | 14 (12.0%) | 3 (2.6%) |
| Caribbean country holdout | Local drift | 117 | 40 (34.2%) | 27 (23.1%) | 11 (9.4%) | 1 (0.9%) |
| Caribbean country holdout | Fixed damped drift | 117 | 58 (49.6%) | 36 (30.8%) | 7 (6.0%) | 0 (0.0%) |
| Caribbean country holdout | Fixed ridge | 117 | 86 (73.5%) | 38 (32.5%) | 5 (4.3%) | 0 (0.0%) |
| Caribbean country holdout | Persistence | 117 | 64 (54.7%) | 56 (47.9%) | 21 (17.9%) | 2 (1.7%) |
| Caribbean country holdout | Fixed forest | 117 | 86 (73.5%) | 57 (48.7%) | 17 (14.5%) | 7 (6.0%) |
| Pacific geographic transfer | Local drift | 70 | 30 (42.9%) | 17 (24.3%) | 3 (4.3%) | 1 (1.4%) |
| Pacific geographic transfer | Fixed damped drift | 70 | 42 (60.0%) | 27 (38.6%) | 6 (8.6%) | 1 (1.4%) |
| Pacific geographic transfer | Fixed ridge | 70 | 53 (75.7%) | 31 (44.3%) | 5 (7.1%) | 1 (1.4%) |
| Pacific geographic transfer | Persistence | 70 | 60 (85.7%) | 37 (52.9%) | 16 (22.9%) | 4 (5.7%) |
| Pacific geographic transfer | Fixed forest | 70 | 55 (78.6%) | 36 (51.4%) | 9 (12.9%) | 2 (2.9%) |

![Exceedance curves](figures/01_exceedance.png)

Figure 1. Selected conventional and pooled baselines, using identical eligible observations inside each design.

## 2. What if over-forecasting is more costly?

Weighted error equals overprediction cost multiplied by positive signed error, or underprediction cost multiplied by its magnitude when signed error is negative. Costs are unitless comparative weights, so the loss has percentage-point-equivalent units. These are illustrative decision preferences, not actual economic costs.

| Design | Over:under | Lowest observed loss | Loss |
| --- | --- | --- | --- |
| Caribbean rolling origin | 1:1 | Local drift | 1.4048 |
| Caribbean rolling origin | 2:1 | Fixed damped drift | 1.9179 |
| Caribbean rolling origin | 5:1 | Fixed damped drift | 2.6062 |
| Caribbean rolling origin | 1:2 | Local drift | 2.0739 |
| Caribbean rolling origin | 1:5 | Local drift | 4.0813 |
| Caribbean country holdout | 1:1 | Local drift | 1.4048 |
| Caribbean country holdout | 2:1 | Fixed damped drift | 1.9179 |
| Caribbean country holdout | 5:1 | Fixed damped drift | 2.6062 |
| Caribbean country holdout | 1:2 | Local drift | 2.0739 |
| Caribbean country holdout | 1:5 | Local drift | 4.0813 |
| Pacific geographic transfer | 1:1 | Local drift | 1.5344 |
| Pacific geographic transfer | 2:1 | Tuned damped drift | 2.2822 |
| Pacific geographic transfer | 5:1 | Fixed damped drift | 3.1143 |
| Pacific geographic transfer | 1:2 | Local drift | 2.2659 |
| Pacific geographic transfer | 1:5 | Local drift | 4.4606 |

![Asymmetric loss curves](figures/02_asymmetric.png)

Figure 2. Illustration of how forecast rankings can depend on asymmetric error costs.

## 3. Threshold decisions and false reassurance

For an illustrative threshold h, an observed or forecast internet-use value at or above h is classified as at-or-above. A false-above classification means the forecast exceeded the threshold when the observation did not. A false-below classification means the opposite. Neither classification determines readiness for digital government: national internet use is only one input. False-above rates use actual-below rows as denominator, and false-below rates use actual-at-or-above rows. A zero denominator remains missing.

| Design | Method | n | False above | False below | All disagreement |
| --- | --- | --- | --- | --- | --- |
| Caribbean rolling origin | Local drift | 117 | 4/96 | 2/21 | 5.1% |
| Caribbean rolling origin | Fixed damped drift | 117 | 0/96 | 5/21 | 4.3% |
| Caribbean rolling origin | Fixed ridge | 117 | 1/96 | 1/21 | 1.7% |
| Caribbean rolling origin | Persistence | 117 | 0/96 | 6/21 | 5.1% |
| Caribbean rolling origin | Fixed forest | 117 | 2/96 | 6/21 | 6.8% |
| Caribbean country holdout | Local drift | 117 | 4/96 | 2/21 | 5.1% |
| Caribbean country holdout | Fixed damped drift | 117 | 0/96 | 5/21 | 4.3% |
| Caribbean country holdout | Fixed ridge | 117 | 1/96 | 1/21 | 1.7% |
| Caribbean country holdout | Persistence | 117 | 0/96 | 6/21 | 5.1% |
| Caribbean country holdout | Fixed forest | 117 | 2/96 | 9/21 | 9.4% |
| Pacific geographic transfer | Local drift | 70 | 0/64 | 0/6 | 0.0% |
| Pacific geographic transfer | Fixed damped drift | 70 | 0/64 | 1/6 | 1.4% |
| Pacific geographic transfer | Fixed ridge | 70 | 0/64 | 1/6 | 1.4% |
| Pacific geographic transfer | Persistence | 70 | 0/64 | 1/6 | 1.4% |
| Pacific geographic transfer | Fixed forest | 70 | 0/64 | 1/6 | 1.4% |

![Threshold classification disagreement](figures/03_threshold.png)

Figure 3. The 70%, 80%, and 90% values are sensitivity cutoffs only.

## 4. Influence of single country or year

Deleting each evaluated country or year from saved paired errors checks whether an observed average contrast is driven by one cluster. This does not refit models or create independent results. Positive differences favour local drift under MAE.

| Design | Omit | Cases | Min delta (pp) | Max delta (pp) | Nonpositive |
| --- | --- | --- | --- | --- | --- |
| Caribbean country holdout | iso3 | 14 | 0.2851 | 0.5178 | 0 |
| Caribbean country holdout | year | 9 | 0.3786 | 0.5246 | 0 |
| Caribbean rolling origin | iso3 | 14 | 0.2755 | 0.4522 | 0 |
| Caribbean rolling origin | year | 9 | 0.3286 | 0.4669 | 0 |
| Pacific geographic transfer | iso3 | 10 | 0.3839 | 0.7524 | 0 |
| Pacific geographic transfer | year | 9 | 0.5228 | 0.7244 | 0 |

## 5. Recommended institutional implementation

A government monitoring team should define loss, cutoffs and acceptable error with service managers and affected communities before deploying any forecast. Use a transparent benchmark as a default candidate, not an automatic model approval. Retain data vintages, report the coverage denominator and reasons for missingness, compare models under the agreed loss, and require human review whenever a high-consequence decision is contemplated. A separate pilot with prospective release dates and disaggregated evidence is necessary.

## Reproducibility and limitations

All computations are descriptive and post-hoc. Additional comparison cells are not independent samples and no p-values or confirmatory significance claims are generated. The archived R8 output manifest and original metrics are checked before computing the diagnostics. Earlier regional validation does not imply independently sourced or real-time evidence. Actual users, deployment benefits and official threshold tolerances were not measured. The supplement does not establish causal policy impacts.
