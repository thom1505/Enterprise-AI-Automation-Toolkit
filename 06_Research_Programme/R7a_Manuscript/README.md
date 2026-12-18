# Evidence-preserving digital transformation decision support

**Bridgewell Advisory Ltd. | Integrated research manuscript, version 0.1 | 18 December 2026**

**Status:** Exploratory technical working paper. Not peer reviewed, independently validated, or an account of commissioned work.

## Abstract

Public-sector digital transformation requires evidence that is both technically reproducible and operationally useful. This study presents an integrated decision-support framework linking knowledge retrieval, digital inclusion analysis, cybersecurity programme scheduling and innovation ecosystem planning. The framework preserves the distinct evidentiary meaning of public indicators, synthetic experiments and proposed deliverables rather than collapsing them into one readiness score. A source-pinned demonstration reuses archived experiments and performs selected software replays. In the authored retrieval benchmark, gated MiniLM achieved 96.7% recall@3 and abstained on 80% of unsupported questions; the 2024 inclusion snapshot covered 13 of 14 selected countries. A bounded scheduling algorithm found 468 feasible cases out of 1,500 fictional calendars, compared with 397 for a list heuristic. Exact portfolio enumeration recovered 152 otherwise missed feasible cases in 1,000 synthetic trials. The integrated mission schedule contained 14 tasks over 21 business days. These results establish exploratory software capabilities, not real-world intervention effectiveness. Independent assessment and a temporally held-out PyCaret study are proposed.

**Keywords:** digital transformation; information retrieval; digital inclusion; scheduling; innovation ecosystems; reproducible research; machine learning.

## 1. Research question and design

Can a modular research-software framework support four types of consultancy decisions while maintaining traceable evidence, reproducible calculations, and explicit uncertainty? The contribution investigated here is the integration architecture and controlled experimental evaluation, not a claim that the individual algorithms are novel.

**Method.** Four independently executable modules feed an evidence register, a dependency- and resource-constrained planning layer, and a local review gate. R7a pins 19 input files to an earlier source commit. It replays selected lexical, inclusion, cyber, innovation and workflow operations. The neural retrieval results are archived R2c outputs, not a new R7a neural-model run [1–6]. The eight chart data files used in this manuscript were matched to GitHub blob hashes at the published R7a commit [1].

**Interpretation rule.** Published descriptive observations describe recorded conditions; synthetic experiments test algorithms under specified assumptions; proposed plans describe potential work. None is a measured client outcome or an official ITU assessment. The four workstreams are not assigned a common score.

<!-- PAGE -->

## 2. Enterprise AI: evidence retrieval and abstention

**Question.** Can an evidence retrieval component return relevant institutional passages while refusing unsupported requests?

The R2c CPU experiment compared lexical, latent-semantic, dense and hybrid retrieval on 32 fictional passages. The 25 authored development questions comprised 15 answerable and 10 unsupported questions. Eleven methods produced 275 repeated query-method evaluations. Fifteen reserved author-draft questions were neither embedded nor scored. Gated MiniLM uses a fixed similarity threshold of 0.35; it was illustrative, not calibrated on independent data [2].

![Figure 1. Selected retrieval methods. Percent of relevant returned passages, recall at three results, and fraction of unsupported queries returning nothing.](figures/01_retrieval.png)

**Finding.** Gated dense retrieval returned 65.6% relevant passages, compared with BM25's 43.3%; recall@3 was 96.7% versus 86.7%. It abstained on 8 of 10 unsupported questions versus 3 of 10 for BM25, while no answerable query was rejected by the gated dense method (0 of 15). Dense forced retrieval reached 100% recall but returned results for every unsupported question. The hybrid retained 96.7% recall but abstained on only 30% of unsupported questions.

**Why it matters.** Selecting a method purely for recall can increase irrelevant evidence. For an institutional assistant, the candidate should be evaluated with an explicit refusal mechanism and human approval. The gated variant merits further assessment; no method has been adopted.

**Boundary.** Selection of the illustrated methods is for clarity; the full 11-method table is archived [2]. Metrics depend on authored evidence labels, repeated questions and a small synthetic corpus; no generative correctness, hallucination rate, production security, or actual staff productivity was measured. Returned precision follows the archived definition, including zero for empty returns. R7a replayed 75 lexical query-method observations; it did not rerun MiniLM.

**Consultancy application.** Build a knowledge inventory, benchmark retrieval and unsupported-query behaviour, define human approval controls, and prepare a pilot evaluation protocol before connecting client systems.

<!-- PAGE -->

## 3. Digital inclusion: a defensible common-year baseline

**Question.** Where do recorded national internet-use rates differ, and what additional evidence is required to identify barriers?

R4a transcribed rounded values from the World Bank World Development Indicators display (indicator IT.NET.USER.ZS, provider ITU). The selected cohort is the 14 sovereign full CARICOM members; Montserrat and associate members are excluded. Use the same observation year. Suriname's 87% latest displayed observation was for 2023, so it is excluded from the 2024 comparison, not replaced with zero [3].

![Figure 2. Rounded internet-use observations for the 13 selected countries with 2024 values. Dashed line is the unweighted country mean; Trinidad and Tobago is highlighted.](figures/02_inclusion.png)

**Finding.** Coverage is 13/14 (92.9%). The unweighted country mean is 76.2%, median 77%, and range 48–92%, a 44-percentage-point difference. Trinidad and Tobago is 82%. Seven of the 13 observations fall below an illustrative 80% threshold; the threshold is not an official target or funding rule.

**Why it matters.** The observed variation supports targeted needs assessments, not a ranking of the quality of digital policy. National internet use cannot identify age, disability, gender, rural, affordability or skills barriers.

**Boundary.** The dataset is a rounded public-table transcription; full-precision API acquisition and additional subgroup evidence remain outstanding. It is not population-weighted, does not estimate regional population use and contains no causal inference. A historical PyCaret experiment is proposed in Section 7 rather than presenting forecasts based on one cross-section.

**Consultancy application.** Supply a source register, country baseline, disaggregation gap matrix, stakeholder consultation plan and measurable inclusion indicators for a client-specific assessment.

<!-- PAGE -->

## 4. Cybersecurity: feasible delivery under resource constraints

**Question.** Does a bounded planning algorithm recover feasible programme schedules that a simpler sequential heuristic misses?

The R5d software study fixes task portfolios and uses authored dependencies, deadlines, role availability, absences and non-preemptive business-day work blocks. It compares topological list scheduling with a bounded search planner that checks time windows and specialist capacity. A verified feasible schedule need not minimize completion time [4].

![Figure 3. Scheduling comparison using the same 1,500 seeded fictional cases. Grey denotes list cases not scheduled (upper) and planner cases proven infeasible within the model (lower).](figures/03_cyber.png)

**Finding.** The list heuristic found 397 feasible cases (26.5%); the bounded planner found 468 (31.2%), recovering 71 list failures. The remaining 1,032 cases were classified infeasible under the model; none reached the search limit in this benchmark. The revised pruning reduced the observed maximum nodes from 3,000 to 12 and unresolved cases from six to zero. All 150 exhaustive-start oracle comparisons agreed and 18 malformed probes were rejected.

A separate one-node cutoff deliberately returned unresolved rather than falsely claiming infeasibility. Among 27 fixed portfolio/calendar variants, 18 were feasible; five of the nine non-feasible variants became feasible under a separately evaluated five-business-day extension.

**Why it matters.** A programme manager can test whether recommended interventions fit the available specialist time and dependencies, identify schedule failure, and present alternative delivery assumptions without silently reducing scope.

**Boundary.** No client system was scanned or assessed; no cybersecurity maturity, risk reduction, real cost or actual timetable is inferred. Calendar assumptions exclude actual holidays and use prescribed task durations. Observed search improvement applies only to this synthetic study.

**Consultancy application.** Prepare a control-evidence register, prioritized remediation plan, explicit resource and deadline assumptions, verified feasible schedules, and a client review mechanism.

<!-- PAGE -->

## 5. Innovation ecosystem: describe context, then test planning logic

**Question.** Can public context be separated from a transparent allocation method for hypothetical ecosystem interventions?

R6a transcribed 2026 WIPO GII input and output ranks for four selected Caribbean economies, then used six desk-identified stakeholder groups to structure proposed consultations. No stakeholder was contacted. Rank numbers are ordinal, and a rank difference is not an efficiency measure [5].

![Figure 4. Input and output rank comparison. Four selected economies; 139 economies in the edition.](figures/04_innovation_ranks.png)

The independent portfolio exercise enumerated 147 dependency-closed portfolios from 1,024 subsets of ten fictional interventions. Exact enumeration maximized additive lower-bound planning points under stated budget, staff-day and community requirements; a simple sequential greedy procedure served as comparator.

![Figure 5. Feasible scenarios from 1,000 fictional portfolio trials.](figures/05_portfolio.png)

**Finding.** Exact enumeration found 907 feasible cases versus 755 for greedy, recovering 152. On 755 common feasible cases, it improved modeled lower-bound utility in 339 and tied in 416. The default illustrative portfolio cost 64 of 70 assumed USD thousands, used 36 staff-days and scored 24 lower-bound planning points.

**Boundary.** WIPO ranks do not determine fictional utilities, prices or actual returns. The four economies are not a complete regional sample. Neither superior institutional output nor impact is established; cost and score assumptions need stakeholder and budget validation.

**Consultancy application.** Prepare a country profile, stakeholder map and interview instruments; validate priorities with stakeholders; then present transparent investment choices under client-approved constraints.

<!-- PAGE -->

## 6. Integrated programme and evidence governance

R7a combines the four modules without pooling incompatible measurements. The demonstration reconciles selected archived results, drafts four workstream plans with 16 proposed requirements, and generates a resource-constrained programme calendar. The default mission has 14 tasks and one specialist slot per role. It proposes 21 business days within a 25-day horizon [1].

![Figure 6. Default integrated demonstration schedule. Day 1 corresponds to 11 January 2027; day 21 is 8 February. The four remaining business days are not assigned. Planned dates exclude weekends, not public holidays.](figures/06_calendar.png)

**Validation.** Six of 15 calendar scenarios were feasible; nine were infeasible. Four extra mission replays covered Jamaica, Barbados, a compressed calendar and a constrained-finance case. R7a reports 25 passing unit tests and 500 blocked seeded corruption or stale-review probes across five categories [6]. R3b earlier demonstrated human review, rejection and local release with four scripted cases.

**Operational significance.** Maintain a separate evidence register, generate a scoped delivery plan, record unresolved constraints and use a review gate before local release. The R7a default plan is explicitly unreviewed; no external actions occurred.

**Boundary.** Hash checks against a trusted manifest detect defined changes; they do not provide authentication, digital signatures, penetration-test evidence or tamper-proof guarantees against an authorized owner. Schedule and proposed requirements are demonstration artefacts, not contractual commitments or completed client work.

<!-- PAGE -->

## 7. Next experiment: PyCaret and historical digital inclusion

**Proposed research question.** Does a pooled machine-learning model improve one-year-ahead national internet-use estimates over simple persistence and drift baselines?

**Status: not executed.** No PyCaret result, prediction or accuracy score is included. The historical WDI panel and an isolated Python environment must be acquired and validated first. The proposed study uses the full-precision IT.NET.USER.ZS annual observations for the same 14-country cohort, 2000–2024, with no imputation of missing target values.

![Figure 7. Proposed temporal partition of target years, not results. Lag data start in 2000.](figures/07_pycaret_design.png)

**Protocol.** Use only the three preceding consecutive observed annual internet-use values and target year as predictors. Fit ridge regression and random forest through PyCaret on 2003–2018 target years; compare against persistence (last observed year) and drift (extrapolated one-year change). Choose the ML candidate using 2019–2021 validation MAE, then refit it once on training plus validation. Evaluate the frozen procedure on 2022–2024 target years. No shuffled temporal split or use of holdout scores to tune the models. This is a rolling one-step retrospective evaluation using prior observed years, not a multi-year future projection or an as-of-vintage forecast.

**Required results charts after execution.** Report validation and final-test MAE separately (percentage points); show held-out observed versus predicted values, residuals by country/year, and the data availability matrix. Record RMSE, mean bias, equal-country macro MAE, coverage, and the raw versus bounded [0,100] predictions. Report a negative result if ML does not outperform the simple benchmarks.

**Reproducibility gate.** Store the exact API response, source/date and file hashes, exclusion log, features/partitions, model configuration, versions, predictions and reproducible metrics. Reject inadequate coverage or invalid data before fitting. Do not publish numerical charts until a successful, validated run produces them. PyCaret is a proposed tool, not a source of evidence about policy impact.

<!-- PAGE -->

## 8. Discussion, limitations and publication agenda

The manuscript's strongest claim is an engineering one: distinct decision-support modules can be integrated while preserving source provenance, explicit resource constraints and review status. The synthetic comparisons show why baselines, failure cases and reproducible software are useful. The public snapshots illustrate the need for local evidence; they do not validate policy impacts. WNTR-style open research software is the intended standard of documentation, testing, repeatable examples and transparent maintenance, not an assertion of comparable maturity or external adoption.

Before peer review: complete a literature review and novelty comparison; validate live public data and obtain independent relevance labels; use a preregistered holdout and sensitivity analysis; recruit stakeholders with appropriate permissions and ethics review; compare against stronger established baselines; measure real user and programme outcomes; establish licensing, author contributions and AI-use disclosure. Separate statistical uncertainty from scenario assumptions. Retain all negative and failed results. Do not submit this working paper as a completed empirical validation.

## References and reproducibility

All project references below are pinned to the published R7a GitHub commit, `90eaed73f7d832386f04ab9000c46c0f7a890479` (18 December 2026). Source file paths and Git blob hashes are in the accompanying source register. The original provider URLs below are recorded in the repository; the public datasets were not freshly acquired for this manuscript.

1. Bridgewell Advisory. Integrated research execution, [R7a report and code](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/90eaed73f7d832386f04ab9000c46c0f7a890479/05_Shared_Infrastructure/R7a).
2. Bridgewell Advisory. [R2c pretrained retrieval results](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/90eaed73f7d832386f04ab9000c46c0f7a890479/06_Research_Programme/results_R2c).
3. Bridgewell Advisory. [R4a digital inclusion](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/90eaed73f7d832386f04ab9000c46c0f7a890479/02_Digital_Inclusion/R4a). World Bank WDI: [IT.NET.USER.ZS](https://data.worldbank.org/indicator/IT.NET.USER.ZS); primary provider ITU.
4. Bridgewell Advisory. [R5d cyber programme scheduling](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/90eaed73f7d832386f04ab9000c46c0f7a890479/03_Cybersecurity/R5d).
5. Bridgewell Advisory. [R6a innovation ecosystem](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/90eaed73f7d832386f04ab9000c46c0f7a890479/04_Innovation_Ecosystems/R6a). WIPO: [Global Innovation Index ranking](https://www.wipo.int/gii-ranking/en/rank).
6. Bridgewell Advisory. [R7a development validation](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/blob/90eaed73f7d832386f04ab9000c46c0f7a890479/05_Shared_Infrastructure/R7a/VALIDATION.md).
7. PyCaret. [Regression API](https://pycaret.readthedocs.io/en/latest/api/regression.html) (proposed method; not executed).
