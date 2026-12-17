# Bridgewell Advisory: v0.2 exploratory retrieval benchmark

24 author-labeled questions (18 answerable, 6 unsupported); 6 synthetic passages; top 3.

| Method | Returned precision | P@3 | Recall@3 | MRR@3 | Unsupported abstention | Answerable abstention |
|---|---:|---:|---:|---:|---:|---:|
| v0.1 lexical | 59.3% | 40.7% | 100.0% | 97.2% | 33.3% | 0.0% |
| BM25 | 59.3% | 40.7% | 100.0% | 100.0% | 33.3% | 0.0% |
| BM25 coverage | 79.6% | 29.6% | 83.3% | 83.3% | 66.7% | 16.7% |

Metrics are macro-averaged over answerable questions except unsupported abstention, which is averaged over unsupported questions. Returned precision is zero for an empty result; P@3 divides by 3. An unsupported query is counted as abstained only when no passages return. MRR measures the reciprocal rank of the first relevant passage. F1 in JSON is the harmonic mean of macro returned precision and recall.

BM25 uses k1=1.5, b=0.75; the coverage variant requires at least half the distinct normalized query tokens in each returned passage. This threshold is illustrative, not calibrated.

Latency is informational: the baseline reads files each query while BM25 uses an in-memory corpus, so timings are not a controlled speed comparison.

## Limitations

Small fictional corpus; author-assigned labels; no independent held-out corpus; some unsupported queries share vocabulary with relevant policies. No claim of production accuracy or generative AI performance. Retrieval of a passage does not establish that it answers the question. No runtime code was changed.

See query_results.csv for each query and summary.json for source hashes and complete metrics.
