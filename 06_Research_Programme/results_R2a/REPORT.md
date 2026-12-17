# R2a | BM25 coverage threshold sensitivity

25 development questions (15 answerable, 10 unsupported); 32 synthetic passages; 11 thresholds; 275 correlated query-method evaluations. 15 reserved queries unscored.

| Threshold | Returned precision | Recall@3 | Unsupported abstention | Answerable abstention |
|---:|---:|---:|---:|---:|
| 0.0 | 43.3% | 86.7% | 30.0% | 13.3% |
| 0.1 | 43.3% | 86.7% | 30.0% | 13.3% |
| 0.2 | 45.6% | 73.3% | 40.0% | 20.0% |
| 0.3 | 56.7% | 63.3% | 70.0% | 33.3% |
| 0.4 | 40.0% | 46.7% | 90.0% | 53.3% |
| 0.5 | 10.0% | 13.3% | 90.0% | 86.7% |
| 0.6 | 6.7% | 6.7% | 90.0% | 93.3% |
| 0.7 | 6.7% | 6.7% | 100.0% | 93.3% |
| 0.8 | 0.0% | 0.0% | 100.0% | 100.0% |
| 0.9 | 0.0% | 0.0% | 100.0% | 100.0% |
| 1.0 | 0.0% | 0.0% | 100.0% | 100.0% |

No threshold is selected. The same development questions are reused across all settings, so 275 evaluations are not 275 independent samples. Coverage is the fraction of distinct normalized query tokens present in each passage. A zero threshold still requires lexical overlap. Empty precision is zero. Recall uses author-assigned sufficient-evidence labels; no claim of exhaustive relevance. No LLM, independent labels, field data or confirmatory inference.

Next: acquire independently authored and sealed test cases, compare semantic/hybrid methods, document threshold decision before opening test labels.
