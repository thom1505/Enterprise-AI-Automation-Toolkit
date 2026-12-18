# R6a protocol — exploratory software study
## Research questions
1. Can a reproducible desk profile preserve evidence provenance and distinguish publication ranks from interview evidence?
2. Under authored fixed planning assumptions, how does exact dependency-closed portfolio selection compare with a sequential benefit/cost heuristic?
3. When utility is uncertain within authored lower/central values, how often does choosing the lower-point optimum improve the lower score versus choosing the central optimum?

## Data and method
Frozen four-economy WIPO 2026 rank transcription, six official website candidate records, seven ITU canvas domains, and a separate ten-item fictional catalogue. No scores or costs are estimated from WIPO or from organizations. Rank difference is output rank minus input rank. No significance test for ordinal differences; no claim of a representative sample.

For binary item choices x_i, choose a subset satisfying sum(c_i x_i) <= B, sum(d_i x_i) <= D, x_i <= x_j for every prerequisite j, and sum(l_i,community x_i) >= F. Maximize sum_i sum_k w_k l_ik x_i; alternative uses central values u_ik. Lower endpoints are jointly conservative scenarios, not confidence bounds. Weighted additive objective assumes no interactions or saturation apart from prerequisites. Tie-break lower cost, lower staff-days, then lexicographic sorted identifiers. Enumeration of 2^n subsets is exact only for the bounded catalogue (n<=16); not intended for large instances. Greedy selects highest positive weighted lower utility/cost among currently eligible items and rejects if floor is unmet; it neither repairs failed floor nor backtracks.

Seed 260618, 1,000 synthetic perturbations; independent second enumerator on first 100. Repeated synthetic cases are not independent real-world data. Data/score perturbations are transparent in run_study.py; no inferential p-values. Precomputed closed subsets support interactive offline dashboard; browser selects exactly with current controls. 360 predefined cross-language solver checks, including zero budgets and infeasible floors.

## Next study (not executed)
Obtain country focal point approval; purposively recruit multiple organizations per group including rural, disability, gender, youth/adult founders and Tobago representation. Document recruitment/nonresponse and conflict disclosures; consent and store de-identified records separately. Two independent coders assess domain findings with a locked coding guide, reconcile disagreement and record uncertainty. Validate intervention criteria, units, dependencies and costs with multiple stakeholders; reserve independent cases before tuning. Compare with existing planning tools and stakeholder decisions; evaluate time, usability, agreement and decision consequences. Determine sample design and ethics review before collecting human data. Do not release transcripts or personal data.
