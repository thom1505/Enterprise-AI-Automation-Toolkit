# Bridgewell research pilot — development results

Synthetic corpus and author-assigned labels. Reserved domains not scored. No independent validation.

32 passages; 25 development questions; 15 reserved questions; 75 evaluations.

| Method | Returned precision | P@3 | Recall@3 | MRR@3 | Unsupported abstention | Answerable abstention |
|---|---:|---:|---:|---:|---:|---:|
| lexical | 43.3% | 35.6% | 86.7% | 83.3% | 30.0% | 13.3% |
| BM25 | 43.3% | 35.6% | 86.7% | 83.3% | 30.0% | 13.3% |
| BM25 coverage 0.5 | 10.0% | 4.4% | 13.3% | 13.3% | 90.0% | 86.7% |

Macro metrics on answerable questions except unsupported abstention. Empty returned precision is zero. Labels are sufficient-evidence references, not an exhaustive independent relevance judgment. No threshold tuning or reserved evaluation performed.

## Other pilot computations

| Area | Device | Connectivity |
|---|---:|---:|
| Demo urban | 85.0% | 75.0% |
| Demo rural | 70.0% | 50.0% |
| Demo remote | 60.0% | 40.0% |
| Demo small cell | suppressed | suppressed |

| Cyber cohort | Completion | Paired coverage | Mean score change (points) |
|---|---:|---:|---:|
| Demo A | 80.0% | 75.0% | 25.0 |
| Demo B | 80.0% | 66.7% | 16.0 |

Innovation mapping: 6 fictional nodes, 5 undirected ties, density 0.333; isolated nodes: F.

Pilot figures are fabricated input examples, not empirical results about any country, client, training participant or programme. Computational outputs are reproducible calculations only. No actual agent, consultation, training, country profile, or impact evaluation has been delivered.
