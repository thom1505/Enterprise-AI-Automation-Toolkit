# Forecasting internet use in small island developing states: strong conventional baselines, geographic generalisation and dependence-aware evaluation

**Conference review manuscript | R8.1 revision | Exploratory retrospective study**

This review copy identifies Bridgewell Advisory Ltd. and is not anonymised for double-blind submission. Final author list, affiliations, contributions, permissions, conference formatting and AI disclosure require author approval. This is not a submitted, accepted or peer-reviewed article.

## Abstract

National internet-use rates are important monitoring indicators for digital transformation in small island developing states (SIDS), but a forecast that improves on a previous-year value need not improve on a credible conventional trend. We compare eleven methods using the same recent outcome information, including local linear extrapolation, bounded diffusion trends, damped trends, pooled ridge regression and random forests. The frozen World Bank World Development Indicators (WDI) series, derived from the International Telecommunication Union (ITU), covers 14 Caribbean economies in 2000–2024; 117 of 126 potential country-years are eligible for retrospective one-year-ahead evaluation in 2016–2024. An expanding temporal window and a leave-one-country-out design separate the questions of temporal accuracy and transfer across countries. Local drift produced the lowest rolling MAE (1.4048 pp), and Fixed ridge the lowest rolling RMSE (2.3175 pp). The reduction in drift MAE relative to persistence was 45.84%. Crossed country-year resampling, circular year-block sensitivity, training-country deletion refits and complete-case coverage diagnostics differentiate observed rankings from inferential certainty. A geographically external test was locked for 13 UN-member Pacific SIDS; the external run evaluated 70 eligible Pacific country-years; the raw source contains 325 requested annual records, with a fixed ridge minus drift MAE difference of 0.6153 pp. The data share the WDI/ITU provider. Our contribution is a reproducible applied benchmark and a loss-sensitive decision framework, not a new learning algorithm or causal explanation of digital inclusion. Results support transparent model comparisons before adopting machine learning for institutional monitoring.

Keywords: internet use; small island developing states; digital inclusion monitoring; short-horizon forecasting; nested temporal validation; geographic transfer; uncertainty.

External geographical evaluation: Pacific transfer evaluated 70 of 117 scheduled target country-years across 10 of 13 requested countries. The raw source contained 325 annual rows, a different denominator. Local drift led on MAE (1.5344 pp); Local drift led on RMSE (2.5691 pp). Drift reduced MAE by 56.67% relative to persistence. The primary fixed ridge minus drift MAE difference was 0.6153 pp. Same provider; retrospective geographic transfer, not an independent measurement or real-time deployment.

## 1. Introduction and policy motivation

Digitalisation can support education, public services, business activity and access to information. However, the opportunity to participate digitally depends on more than whether someone has recently used the internet. The ITU's universal and meaningful connectivity framework distinguishes availability, affordability, connection quality, devices, skills and security [1]. Caribbean policy research likewise treats digital inclusion as a multidimensional issue that cannot be reduced to a subscription count or national penetration rate [2,3]. Consequently an estimate of national internet use is best understood as one monitoring signal, not a comprehensive inclusion index. It cannot on its own establish whether rural communities, women, older persons or persons with disabilities have equitable access, or whether a specific infrastructure programme is effective.

The practical problem addressed in this study arises when a national monitoring team needs an indicative next observation for a public indicator. Annual reporting can be incomplete, delayed or revised. National series often show sustained local growth, interruptions and eventual saturation. An institution may intend to fit a pooled learning model because multiple neighbouring countries have histories of internet use. Yet a well-performing pooled model is not automatically more useful than an inexpensive local trend. The relevant decision is comparative: does the more complex model deliver enough improvement, in the particular loss function of interest, to justify its additional complexity and maintenance? We examine that question using country-year predictions and transparent comparison rules rather than relying on model complexity as a proxy for analytical quality.

The regional motivation is especially relevant in SIDS. ITU's dedicated SIDS assessment reports substantial expansion in use alongside constraints on infrastructure, affordability and capacity [4]. The Caribbean measurement agenda described by Døhl Diouf and Alexander [3] underscores the need to improve harmonised data and make measurements practically useful. These documents motivate a benchmark that exposes coverage and uncertainty instead of supplying unqualified results. They do not imply that an internet-use predictor measures every component of connectivity or that all Caribbean economies can be compared without qualification.

The study asks three linked questions. RQ1: how do strong simple and bounded trends compare with pooled machine-learning methods when the same lag information and retrospective temporal test observations are used? RQ2: how does performance change when the evaluated country's data are removed from model fitting and parameter selection, while its three most recent observations remain known for prediction? RQ3: which conclusions are sensitive to metric, missingness, uncertainty resampling structure, and perturbation of the training-country sample? A prespecified extension, RQ4, asks whether a Caribbean-trained approach transfers to an explicitly separate Pacific group. A positive answer to RQ4 requires execution against those countries, not inference from Caribbean holdouts.

Our proposed contribution is the combined transparent benchmark: previously published R7c results are preserved, stronger forecast alternatives are added on a common evaluation panel, transfer tests distinguish country exclusion from geographical external validation, and outcome differences are interpreted in percentage points with dependence and operational losses made explicit. Forecasting with drift, diffusion and ridge is established work. We do not claim a first regional forecast, novel algorithm, or a universally superior model. Demonstrating that a sophisticated model does not outperform an appropriate benchmark can be a legitimate applied contribution when the comparison is carefully bounded and reusable.

## 2. Literature and scientific positioning

### 2.1 Internet diffusion and determinants of access

Research on cross-country internet diffusion predates current machine-learning methods. Kiiski and Pohjola [5] used a Gompertz diffusion formulation with internet hosts in a multi-country investigation. Their outcome and period differ from the percentage of individuals using the internet studied here. Andrés et al. [6] examined adoption trajectories across countries and income groupings with S-shaped curves. These contributions make a purely linear extrapolation insufficient as the only conventional comparison: adoption rates have an upper bound, and the growth regime may change as use approaches saturation. We therefore include short-window bounded logistic and Gompertz trends. They are simple transformed local forecasts, not fitted structural diffusion processes, and their predictive performance does not identify behavioural diffusion parameters.

Chinn and Fairlie [7] examined economic, demographic and infrastructure correlates of cross-country computer and internet penetration. Their broader explanatory perspective helps distinguish prediction from explanation. Income, education, regulation, affordability and other structural factors matter for development analysis, but this study intentionally fixes the information set to recent historical use to scrutinise whether pooled models add forecast value. It does not test covariate causality or conclude that socioeconomic or broadband indicators are irrelevant. Integrating such features properly would require time-stamped availability, common-case comparisons and a separate design.

Regional literature supplies a complementary perspective. Alexander, Døhl Diouf and Prescod [2] reviewed Caribbean policy frameworks and incorporated qualitative evidence from ICT focal points. Døhl Diouf and Alexander [3] reviewed measures that support digital inclusion. These sources address the policy substance and measurement gaps that one-step numerical accuracy cannot resolve. As a result, we deliberately use the title's term internet use rather than digital inclusion index. A monitoring agency would need local disaggregated evidence and consultation before turning national forecasts into interventions.

### 2.2 Forecasting benchmarks and dependence

Hyndman and Athanasopoulos [8] present benchmark forecasting methods and rolling-origin evaluation. A previous observation is an important baseline, but local trends and damped trends are also plausible alternatives. One should distinguish the conventional long-history random-walk-with-drift estimator from our local one-change extrapolation: the latter is a specific recent-change rule, not a comprehensive implementation of all drift estimators. Its transparency and use of the same recent information make it relevant to resource-constrained monitoring. The expanded comparison includes an average of two recent changes, shrinkage of the last change, and bounded transformed trends to avoid a weak benchmark comparison.

The M4 competition [9] demonstrates the broader importance of large comparative forecasting experiments and evaluation across competing methods. Its datasets, methods and scales differ fundamentally from ours. We use that lesson to prioritise fair benchmarking, not to infer the outcome of this small regional experiment. For dependent data, training and evaluation must respect the forecast use case. Bergmeir, Hyndman and Koo [10] explain that validity of cross-validation in autoregressive settings depends on assumptions; Roberts et al. [11] describe the risks of random validation with structured data in another applied field. We therefore use chronological outer and inner splits, and a geographic holdout that prevents parameters being selected on a target country's outcomes. Neither procedure removes all possible data vintage and source-estimation issues.

Owen [12] studies crossed row-column resampling for unbalanced structures. The resampling used here is motivated by that concept but is specifically applied to paired country-year loss differences conditional on fitted predictions. It is not a formal proof of coverage for overlapping forecasting windows. Circular year blocks supplement independent year draws because adjacent years may share shocks. With only nine evaluation years, these alternatives support sensitivity interpretation rather than precise significance testing.

### 2.3 Direct comparator: Southeast Asian forecasting

Tenzin, Yangdon, Wangdi and Choden [13] published a one-year-ahead internet-use comparison for eleven ASEAN members in September 2026. Their predictor set included lagged use and mobile subscriptions, and they examined the increment from fixed broadband. Their published abstract reports a nested ridge MAE of 3.70 percentage points compared with 5.04 for persistence, with a crossed resampling interval including zero for the improvement. The full article confirms the different feature set and temporal comparison. Our study uses the same type of outcome and outer period but a different region and feature specification. It deliberately strengthens the conventional alternatives and tests geographic exclusion and transfer. Their errors and ours cannot be read as a country or algorithm league table: targets, data completeness, trajectory variation, predictors and evaluation observations differ. Their study is a contextual comparator, not an independently reproduced result. Its publication metadata was verified against the publisher and full PDF; no claim about its indexing, review quality or reproducibility is necessary for this comparison.

This is a targeted narrative literature review conducted for revision, rather than a systematic review with exhaustive database screening. It establishes that the ingredients of the method are known and identifies a narrower applied question. Before final submission, a domain scholar should broaden the search for Caribbean and SIDS forecasting studies, document search dates and inclusion criteria, and confirm that the specific comparative contribution is sufficiently distinct at the intended venue.

## 3. Data, provenance and eligibility

The outcome is WDI indicator IT.NET.USER.ZS, expressed as percentage of the population. WDI metadata attributes the underlying observations to the ITU's World Telecommunication/ICT Indicators Database [14]. The country group is the fourteen sovereign CARICOM members represented in the R7 research panel. The raw file contains 350 requested country-year records for 2000–2024. We use a frozen response archived by the prior study, retrieved on 18 December 2026 with WDI update dated 16 December 2026. Its recorded SHA-256 is checked at execution; no current API value is silently substituted. The underlying ITU measures and survey or estimation methods may differ by country and year. WDI identifies a CC BY 4.0 license for the indicator; attribution to ITU is required in the evidence package.

A row is eligible only if the target year's observation and all three preceding annual observations are present. No missing cells are set to zero, and no interpolation is introduced. Lag construction uses sorted country-year grids and exact consecutive years. Range checks reject values outside 0–100. The resulting modelling panel contains 295 rows; 117 of these are in the 2016–2024 evaluation period. A complete panel would contain 126 evaluation cells. The nine excluded cells are attributable to missing observations within the target-and-lag window, not selective deletion of large errors. Dominica lacks four eligible evaluation cells in 2018–2021 and Suriname lacks five in 2020–2024. The complete-case estimates may therefore underrepresent circumstances where observations are sparse.

The external group is predetermined as the thirteen UN-member Pacific SIDS listed by UN DESA [15]: Fiji, Kiribati, Marshall Islands, Federated States of Micronesia, Nauru, Palau, Papua New Guinea, Samoa, Solomon Islands, Timor-Leste, Tonga, Tuvalu and Vanuatu. The intended raw request covers 325 cells over the same 25 years. External eligibility follows exactly the same rules. Pacific values never enter pooled fitting or inner model selection, but the held-out target's three available lags are used by all methods. This is external geographic evaluation, not zero-history forecasting, and uses the same international data provider. The protocol was locked locally before trying to acquire the external outcomes; it is not a registered confirmatory study and not independent-source validation. The executed external source has WDI last-update date 2026-12-16 and SHA-256 f5dee7fe1d59f508fdd7ce0fce8e599c1451d123a8c0bb9e6f97fd9177362781. The raw response and its receipt must be archived separately with the result.

The main estimand is equally weighted error for eligible country-years, with a secondary country-macro measure giving equal weight to each observed country. It is not a population-weighted measure of regional internet use. Latest-revised WDI retrospective records cannot guarantee that the input observations were published at the historical forecast origin. Practical real-time use would require archival release vintages or a prospective evaluation that freezes available features before targets are released.

## 4. Forecast specifications

Let y(c,t) denote reported percentage use for country c and year t. For local forecasts, a, b and c3 denote the three preceding observations in newest-to-oldest order: y(t−1), y(t−2), y(t−3). All predictions are bounded to 0–100. We compare eleven prespecified method identifiers in the R8 local protocol. The earlier R7c outcomes were already available; comparisons within the Caribbean are explicitly exploratory.

Persistence uses a. Local drift uses 2a−b, extrapolating the most recent annual change. Mean change uses a+(a−c3)/2. Fixed damped drift uses a+0.5(a−b). Nested damped drift chooses a multiplier from 0, 0.25, 0.5, 0.75, and 1 by prior temporal verification. These approaches do not estimate a population-level adoption mechanism. They encode short-run extrapolation and shrinkage strategies. Damping may reduce overshoot during a changing growth regime but may also systematically underpredict sustained growth.

Two bounded methods transform the fractions p=y/100 after clipping to [0.005, 0.995]. For logistic trend, z=log(p/(1−p)); for Gompertz trend, z=log(−log(p)). In each case fit a three-point linear trend using times −1, 0, 1 for the oldest to newest observations. The value at time 2 is z̄+(z_newest−z_oldest), obtained by ordinary least-squares slope and intercept. Transform that predicted value back, using the logistic inverse or exp(−exp(z)) respectively. Both methods are bounded and require only the same three lags, although boundary regularisation and the short fitting window can amplify or attenuate extrapolation. Their comparison is important precisely because there is no guarantee that bounded diffusion-inspired trends beat simple linear drift.

The pooled models use target year and the three preceding annual values. Fixed ridge is the original unstandardised R7c model with alpha=1. Nested scaled ridge fits a StandardScaler only on each training split, then a ridge estimator with alpha chosen from 0.01, 0.1, 1, 10, 100. Scaling changes the effective penalty, so this is a distinct model, not a cosmetic reimplementation. Fixed random forest uses 128 trees, maximum depth 5, minimum leaf size 3, and a fixed random-state value 271218. Nested forest uses the same tree count and seed but selects among (depth, minimum leaf)=(3,3), (5,3), (5,5). The restricted search is a practical effort to evaluate whether basic regularisation changes the conclusion, not an exhaustive comparison of possible learning architectures.

For pooled fitting, no future target, geographic identity feature, socioeconomic covariate or external Pacific target enters training. Local methods require the target's recent values rather than learning from its preceding targets in a pooled fit. We match evaluation samples across all methods. Training windows need at least 70 eligible rows and eight countries; the inner process must have at least two feasible earlier validation years. These thresholds are protocol-defined quality gates, not statistically derived optimal sample sizes.

## 5. Validation, uncertainty and reproducibility

### 5.1 Temporal and geographic designs

The rolling-origin outer loop trains on targets strictly earlier than each year from 2016 through 2024. All eligible countries in the evaluation year are evaluated together. There are nine outer rolling folds. The geographic holdout additionally removes every training row of the evaluated country; each eligible country-year gives a geographic test fold. The target's historical observations remain usable as its forecasting features. All country exclusions extend to the inner fitting and validation partitions. This design is more demanding than pooled temporal prediction but does not measure transfer to arbitrary unseen regions or countries with no history.

Nested hyperparameters are selected using pooled absolute error over the preceding three eligible validation years. For each inner year, fitting uses only earlier targets within the permissible training countries. Ties use the specified grid order. Scaling is refit inside each inner fold before prediction. The selected settings are then refitted on the full permissible outer training set. The Pacific extension uses the same Caribbean training windows and nested selections as the all-country rolling design, with a disjoint test geography and no Pacific outcomes used for fitting or tuning. The primary external contrast is fixed ridge versus local drift; additional methods are secondary contextual analyses.

An important engineering detail emerged during revision: for a fixed seed, rearranging random-forest training rows changes which observations correspond to bootstrap sample indices. We therefore impose the original R7c sort order of target year followed by country code, and compare each unchanged prediction against the published output. Sorting and a pinned environment cannot establish universal cross-platform byte identity, but make numerical differences discoverable and diagnosable.

### 5.2 Loss and uncertainty

For every eligible country-year, absolute error is |prediction−observation|, and squared error is (prediction−observation)². MAE averages the absolute errors; RMSE takes the square root of mean squared error, emphasizing larger misses. Bias is average signed prediction minus observation. We also report the 90th percentile and maximum absolute error and the country-macro MAE. All error magnitudes are percentage points, not percentages of prediction error. The operational implications of reducing typical error and reducing exceptional losses can differ. We do not silently switch the preferred loss when the rankings change.

The paired primary contrast is fixed ridge absolute error minus local drift absolute error; positive differences favour drift. We use ten thousand resamples of country clusters and years, resampling rows and columns separately. To acknowledge possible serial dependence in shared year effects, we add crossed resampling with circular year blocks of lengths two and three, drawing contiguous ordered years with wraparound. Missing cells remain missing; means are calculated only over selected observed cells, and any empty draw is counted rather than imputed. Intervals are empirical 2.5th and 97.5th percentiles, conditional on the saved predictions, and should not be interpreted as exact confidence coverage for the underlying data-generating process. Nine years, a limited number of country clusters, overlapping training periods and possible source measurement error constrain inference.

A practical comparison margin of ±0.25 percentage points was specified as an illustrative decision threshold before external retrieval. It was not elicited from a real agency and must not be mistaken for an accepted policy tolerance. A point difference inside that band is small in this scenario; an interval crossing zero or both sides of the band is inconclusive for universal superiority. Missingness and extreme-error findings must accompany the average. We additionally refit fixed ridge after omitting each Caribbean training country, keeping the rolling evaluation panel fixed. This tests model-fit sensitivity rather than deleting errors from saved predictions. It is not a fully refitted bootstrap confidence interval.

### 5.3 Executable artifact

The Python program freezes protocol settings, parses the source records, audits the panel, stores all outer predictions and inner parameter scores, calculates metrics and resampling summaries, and emits hash manifests for outputs. It fails if fixed-method predictions diverge beyond the numerical tolerance from R7c. The package documents environment versions and includes unit tests for parser completeness, null treatment, bounds, time and country exclusion, and a constant-loss resampling fixture. The main study uses scikit-learn directly; earlier R7b PyCaret experiments remain separate historical evidence. No commercial or inaccessible forecasting engine is needed for R8. Same-environment and cross-platform tests are evidence for executable reproducibility, not proof of independent empirical validity.

## 6. Results

The R8 execution produced 3,344 prediction records over 135 folds. The four unchanged R7c methods matched 936 predictions with maximum absolute difference 2.842e-13 pp. The unit of observation for each Caribbean design remains 117 country-years, not the prediction record count. Local drift had MAE 1.4048 pp in both Caribbean designs; fixed ridge had rolling MAE 1.8007 and holdout MAE 1.8581 pp. The corresponding ridge RMSEs were 2.3175 and 2.3665 pp compared with drift RMSE 2.5341 pp. Fixed forest MAE rose from 2.4260 to 3.2165 pp under country exclusion. The strongest new MAE competitor, tuned damping, achieved 1.4588 pp rolling and 1.5123 pp holdout. Logistic and Gompertz local trends did not displace drift. This is useful empirical information about the comparison window, not evidence against diffusion modelling in general. Nested scaled ridge and nested forest do not improve the best aggregate MAE in either Caribbean design.

Table 1. All model MAEs and RMSEs (percentage points), evaluated on matched rows.

| Design | Model | n | MAE | RMSE | P90 abs. | Max abs. |
| --- | --- | --- | --- | --- | --- | --- |
| Caribbean country holdout | Local drift | 117 | 1.4048 | 2.5341 | 4.255 | 10.516 |
| Caribbean country holdout | Tuned damped drift | 117 | 1.5123 | 2.6162 | 4.356 | 10.516 |
| Caribbean country holdout | Gompertz trend | 117 | 1.6564 | 2.6569 | 3.619 | 10.201 |
| Caribbean country holdout | Mean change | 117 | 1.6853 | 2.7233 | 4.851 | 10.052 |
| Caribbean country holdout | Fixed damped drift | 117 | 1.6884 | 2.5860 | 3.890 | 9.717 |
| Caribbean country holdout | Logistic trend | 117 | 1.7100 | 2.7560 | 4.022 | 10.518 |
| Caribbean country holdout | Fixed ridge | 117 | 1.8581 | 2.3665 | 3.424 | 8.095 |
| Caribbean country holdout | Tuned scaled ridge | 117 | 1.8830 | 2.3923 | 3.682 | 8.092 |
| Caribbean country holdout | Persistence | 117 | 2.5936 | 3.6836 | 6.181 | 13.142 |
| Caribbean country holdout | Tuned random forest | 117 | 3.2055 | 4.9696 | 6.439 | 20.461 |
| Caribbean country holdout | Fixed random forest | 117 | 3.2165 | 4.9532 | 6.439 | 20.461 |
| Caribbean rolling origin | Local drift | 117 | 1.4048 | 2.5341 | 4.255 | 10.516 |
| Caribbean rolling origin | Tuned damped drift | 117 | 1.4588 | 2.5657 | 4.255 | 10.516 |
| Caribbean rolling origin | Gompertz trend | 117 | 1.6564 | 2.6569 | 3.619 | 10.201 |
| Caribbean rolling origin | Mean change | 117 | 1.6853 | 2.7233 | 4.851 | 10.052 |
| Caribbean rolling origin | Fixed damped drift | 117 | 1.6884 | 2.5860 | 3.890 | 9.717 |
| Caribbean rolling origin | Logistic trend | 117 | 1.7100 | 2.7560 | 4.022 | 10.518 |
| Caribbean rolling origin | Fixed ridge | 117 | 1.8007 | 2.3175 | 3.168 | 8.060 |
| Caribbean rolling origin | Tuned scaled ridge | 117 | 1.8320 | 2.3473 | 3.225 | 8.058 |
| Caribbean rolling origin | Fixed random forest | 117 | 2.4260 | 3.3667 | 5.329 | 12.136 |
| Caribbean rolling origin | Tuned random forest | 117 | 2.4260 | 3.3667 | 5.329 | 12.136 |
| Caribbean rolling origin | Persistence | 117 | 2.5936 | 3.6836 | 6.181 | 13.142 |
| Pacific geographic transfer | Local drift | 70 | 1.5344 | 2.5691 | 3.653 | 12.000 |
| Pacific geographic transfer | Tuned damped drift | 70 | 1.5752 | 2.6060 | 3.479 | 12.000 |
| Pacific geographic transfer | Logistic trend | 70 | 1.8595 | 2.6487 | 4.403 | 7.973 |
| Pacific geographic transfer | Gompertz trend | 70 | 1.8653 | 2.6150 | 4.058 | 9.178 |
| Pacific geographic transfer | Mean change | 70 | 1.8960 | 2.8978 | 4.164 | 12.000 |
| Pacific geographic transfer | Fixed ridge | 70 | 2.1497 | 2.8285 | 3.918 | 10.248 |
| Pacific geographic transfer | Fixed damped drift | 70 | 2.1770 | 3.1063 | 4.755 | 10.843 |
| Pacific geographic transfer | Tuned scaled ridge | 70 | 2.1838 | 2.8477 | 3.919 | 10.268 |
| Pacific geographic transfer | Fixed random forest | 70 | 2.8016 | 3.8767 | 5.686 | 15.145 |
| Pacific geographic transfer | Tuned random forest | 70 | 2.8016 | 3.8767 | 5.686 | 15.145 |
| Pacific geographic transfer | Persistence | 70 | 3.5411 | 4.8517 | 7.566 | 17.911 |

### Paired uncertainty and error tails

For rolling evaluation, the primary ridge-minus-drift point difference is 0.3959 pp; for country holdout it is 0.4533 pp. The independent-year crossed intervals and two-year block alternatives include zero; the three-year block intervals have small positive lower endpoints. Neither resampling scheme establishes uniform practical superiority, because the lower bound is not beyond +0.25 pp and the interval patterns vary with the time dependence assumption. P90 absolute errors for rolling drift and fixed ridge are 4.255 and 3.168 pp, respectively. The maximum drift error is 10.516 pp, compared with 8.060 for ridge. These values help explain why MAE and RMSE give different rankings.

Table 2. Primary contrast (pp) and conditional resampling intervals.

| Design | Year resampling | Point | Lower | Upper | Draws |
| --- | --- | --- | --- | --- | --- |
| Caribbean country holdout | IID | 0.4533 | -0.0900 | 0.9831 | 10000 |
| Caribbean country holdout | 2-year block | 0.4533 | -0.0552 | 0.9750 | 10000 |
| Caribbean country holdout | 3-year block | 0.4533 | 0.0078 | 0.9600 | 10000 |
| Caribbean rolling origin | IID | 0.3959 | -0.0935 | 0.8544 | 10000 |
| Caribbean rolling origin | 2-year block | 0.3959 | -0.0581 | 0.8543 | 10000 |
| Caribbean rolling origin | 3-year block | 0.3959 | 0.0048 | 0.8204 | 10000 |
| Pacific geographic transfer | IID | 0.6153 | -0.1501 | 1.4487 | 10000 |
| Pacific geographic transfer | 2-year block | 0.6153 | -0.1176 | 1.5057 | 10000 |
| Pacific geographic transfer | 3-year block | 0.6153 | -0.1180 | 1.5174 | 10000 |

### Training sensitivity and coverage

Fourteen single-country training omissions with refitting yield ridge MAEs from 1.7338 to 2.0031 pp; the local drift comparison remains 1.4048. Removing Jamaica produced the smallest refitted ridge MAE and removing Barbados produced the largest. This is a fit-perturbation experiment on fixed evaluation observations, not a new external test.

### External transfer results

Pacific transfer evaluated 70 of 117 scheduled target country-years across 10 of 13 requested countries. The raw source contained 325 annual rows, a different denominator. Local drift led on MAE (1.5344 pp); Local drift led on RMSE (2.5691 pp). Drift reduced MAE by 56.67% relative to persistence. The primary fixed ridge minus drift MAE difference was 0.6153 pp. Same provider; retrospective geographic transfer, not an independent measurement or real-time deployment.

Conditional paired 95% resampling intervals for the prespecified contrast (pp): IID years: [-0.1501, 1.4487]; 2-year blocks: [-0.1176, 1.5057]; 3-year blocks: [-0.1180, 1.5174]. These intervals are conditional on the fitted predictions, not formal significance claims or a full training-refit bootstrap. Omitted-training-country ridge refits ranged from 2.0688 to 2.3360 pp.

Countries with no eligible evaluation cells: Palau, Vanuatu, Samoa. Missingness is not imputed.

The external run evaluated 70 eligible Pacific country-years; the raw source contains 325 requested annual records, with a fixed ridge minus drift MAE difference of 0.6153 pp. The data share the WDI/ITU provider. The separate geographic test must not be combined with Caribbean results without describing its coverage and source vintage.

![Matched model accuracy by validation design](figures/01_accuracy.png)

Figure 1. MAE and RMSE on identical eligible country-years, in percentage points. Rankings are loss-sensitive; the figures compare models within each design, not independent samples.

![Conditional uncertainty for fixed ridge minus local drift](figures/02_uncertainty.png)

Figure 2. Paired error difference with crossed year-country and circular-year-block sensitivity intervals. Zero denotes equal observed absolute error, not a claim of equivalence. The shaded band shows the illustrative practical margin.

![Country-year eligibility](figures/03_coverage.png)

Figure 3. Eligibility across the evaluation grid. Missing cells are omitted rather than estimated. Coverage reflects whether the target and all three historical observations are reported.

![Training-country omission refits](figures/04_refit.png)

Figure 4. Fixed ridge refitting sensitivity to omitting individual countries from pooled training. The comparison keeps evaluation observations fixed and is distinct from holding out a target country or deleting a saved error.

## 7. Discussion and institutional decision use

The numerical evidence is most useful when interpreted as a model-selection decision under constrained information. A conventional model has a lower barrier to communication, inspection and operational maintenance. An agency could retain a simple trend as its initial benchmark, require any more complex model to demonstrate an agreed material improvement across several validation designs, and retain a human decision on whether the observed improvement is important. A large average error reduction should not erase coverage gaps or tail risk. Conversely, an ML model with lower RMSE may be preferable for a task where exceptional deviations carry disproportionate costs. These are logical consequences of the selected losses, not estimates of financial return or guarantees of policy effectiveness.

The external evaluation is crucial because geographic holdouts within the Caribbean still draw from the same region and dataset. The Pacific grouping includes countries with materially different trajectories and institutional contexts. Establishing a fixed external target list protects against retrospectively choosing favourable countries. The same-provider restriction must remain visible: changes to the WDI compilation or cross-country measurement methods can affect both regions, and sharing a database does not create an independent observation process. A truly independent measurement validation could compare with national statistical office or regulator figures, matched by concept, denominator and date, and document inconsistencies rather than simply pool incompatible series.

The results also illuminate how to build a public analytical dashboard responsibly. The observatory should distinguish eligible country-year count from repeated design-method predictions; disclose missing observations and label the metric units; offer equivalent accessible tables; explain when a filtered comparison involves only one or a few observations; and distinguish external-pending from completed evidence. The interactive presentation is a way to inspect the data and reproducible results, not a replacement for a scientific report and independently reviewed methodology.

For ICT and international-development consultancies, the benchmark provides a working example of data acquisition, provenance, validation gates, error analysis, transfer evaluation, reproducible software and stakeholder-facing reporting. It could support an initial digital indicator assessment and monitoring workflow. It cannot by itself fulfil a consultancy mandate requiring participatory needs assessment, disability inclusion, policy design, security assessment, project implementation or institutional AI adoption. Those services need separate field evidence, technical and policy safeguards, and contractual deliverables. No endorsement by ITU, the World Bank or ECLAC is asserted.

## 8. Limitations and unfinished work

The sample is a restricted Caribbean set, not the entire Caribbean or all SIDS. Nine eligible evaluation cells are missing; the complete-case estimand may favour countries with better reporting. National rates conceal distributional inequalities. WDI values may be model-based, estimated or revised, and source estimation practices are not modelled as observation noise. A frozen retrospective file prevents silent revisions during replication but does not recreate real historical information availability. The study does not establish multiyear forecasting performance, operational nowcasting accuracy or causal impacts of connectivity programmes.

The compared methods use a deliberately narrow information set. More extensive hyperparameter searches, variable availability studies and longer-history methods such as ETS or locally fitted parametric diffusion curves could produce different results. We do not infer a universal hierarchy of statistical and machine-learning models. The short evaluation period and overlapping windows limit inferential claims. Circular year blocks and omitted-country refits test different assumptions; neither substitutes for a larger independent dataset or fully accounted training and observation uncertainty. The practical 0.25-point margin is illustrative.

The Caribbean results informed the R8 design; they cannot be treated as confirmatory on an untouched dataset. External geographic testing was executed under the local locked protocol, without tuning on Pacific outcomes; it was not third-party preregistered. The external run evaluated 70 eligible Pacific country-years; the raw source contains 325 requested annual records, with a fixed ridge minus drift MAE difference of 0.6153 pp. The data share the WDI/ITU provider. Human independent review is not completed. The literature review is narrative and targeted, not systematic. The draft requires author verification, final conference selection and the appropriate anonymisation, AI-use statements, review of rights and licences, and final typesetting. Any earlier public manuscript or repository should be disclosed according to the venue's rules, not concealed.

## 9. Conclusion

Pacific transfer evaluated 70 of 117 scheduled target country-years across 10 of 13 requested countries. The raw source contained 325 annual rows, a different denominator. Local drift led on MAE (1.5344 pp); Local drift led on RMSE (2.5691 pp). Drift reduced MAE by 56.67% relative to persistence. The primary fixed ridge minus drift MAE difference was 0.6153 pp. Same provider; retrospective geographic transfer, not an independent measurement or real-time deployment.

A credible digital monitoring benchmark must combine relevant data, fair alternatives, geographic and temporal validation, explicit error metrics, uncertainty, and honest limitations. The R8 study strengthens the earlier Caribbean artefact by expanding the model family, matching predictive information, testing dependence assumptions, refitting across training-country perturbations and separating the external test protocol from development results. In the exploratory Caribbean sample, Local drift led on rolling MAE and Fixed ridge led on RMSE. Country-holdout results likewise favoured Local drift and Fixed ridge on those respective losses. Crossed intervals and omitted-country refits illustrate why ranking and uncertainty must both be reported. The appropriate conclusion is bounded to the tested data and use case. No result establishes causal digital inclusion, the superiority of one algorithm everywhere, or institutional deployment readiness.

## Data, code and author disclosures

The original frozen data are preserved in the earlier public research repository with source receipt and raw hash; the R8 code and output package includes a protocol, run manifest, tests, per-query results, coverage and numerical visualisations. Attribute ITU as the data provider via World Bank WDI and verify the terms before any additional redistribution. Software licensing and persistent archival citation must be approved by the actual maintainers. AI assistance was used to develop code, documentation, execute analyses, research references, draft text and inspect numerical tests; human authors must review all claims, authorship and institutional responsibility before submission. This disclosure is a draft record of assistance, not a substitute for venue policy. No external human peer review is claimed. The paper must not be submitted automatically.

## References

[1] International Telecommunication Union (ITU). Universal and meaningful connectivity: framework. https://www.itu.int/itu-d/sites/projectumc/aboutumc/

[2] Alexander, D., Døhl Diouf, L., & Prescod, K. (2023). Digital inclusion in Caribbean digital transformation frameworks and initiatives: A review. ECLAC, LC/CAR/TS.2022/6. https://www.cepal.org/en/publications/48652-digital-inclusion-caribbean-digital-transformation-frameworks-and-initiatives

[3] Døhl Diouf, L., & Alexander, D. (2025). Measuring the digital society to advance digital inclusion in the Caribbean. ECLAC, LC/TS.2025/19. https://www.cepal.org/en/publications/81554-measuring-digital-society-advance-digital-inclusion-caribbean

[4] International Telecommunication Union. (2024). Facts and Figures: Focus on Small Island Developing States. https://www.itu.int/itu-d/reports/statistics/facts-figures-for-sids/

[5] Kiiski, S., & Pohjola, M. (2002). Cross-country diffusion of the Internet. Information Economics and Policy, 14(2), 297–310. https://doi.org/10.1016/S0167-6245(01)00071-3

[6] Andrés, L., Cuberes, D., Diouf, M., & Serebrisky, T. (2010). The diffusion of the Internet: A cross-country analysis. Telecommunications Policy, 34(5–6), 323–340. https://doi.org/10.1016/j.telpol.2010.01.003

[7] Chinn, M. D., & Fairlie, R. W. (2007). The determinants of the global digital divide: A cross-country analysis of computer and internet penetration. Oxford Economic Papers, 59(1), 16–44. https://doi.org/10.1093/oep/gpl024

[8] Hyndman, R. J., & Athanasopoulos, G. (2021). Forecasting: Principles and Practice (3rd ed.). OTexts. https://otexts.com/fpp3/

[9] Makridakis, S., Spiliotis, E., & Assimakopoulos, V. (2018). The M4 Competition: Results, findings, conclusion and way forward. International Journal of Forecasting, 34(4), 802–808. https://doi.org/10.1016/j.ijforecast.2018.06.001

[10] Bergmeir, C., Hyndman, R. J., & Koo, B. (2018). A note on the validity of cross-validation for evaluating autoregressive time series prediction. Computational Statistics & Data Analysis, 120, 70–83. https://doi.org/10.1016/j.csda.2017.11.003

[11] Roberts, D. R., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. Ecography, 40, 913–929. https://doi.org/10.1111/ecog.02881

[12] Owen, A. B. (2007). The pigeonhole bootstrap. The Annals of Applied Statistics, 1(2), 386–411. https://doi.org/10.1214/07-AOAS122

[13] Tenzin, J., Yangdon, K., Wangdi, D., & Choden, T. (2026). Forecasting Internet adoption in Southeast Asia with machine learning: Do mobile and fixed broadband improve on temporal persistence? Global Science Today, 1, Article 15. https://doi.org/10.14719/gst.e15

[14] World Bank, World Development Indicators. Individuals using the Internet (% of population), IT.NET.USER.ZS; underlying provider ITU. Frozen Caribbean response retrieved 18 December 2026. https://databank.worldbank.org/metadataglossary/world-development-indicators/series/IT.NET.USER.ZS

[15] United Nations Department of Economic and Social Affairs. Small Island Developing States, UN member group listings. https://sdgs.un.org/topics/small-island-developing-states
