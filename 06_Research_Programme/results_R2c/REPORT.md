# R2c | Pretrained neural and comparative retrieval

32 synthetic passages; 25 development questions (15 answerable, 10 unsupported). 15 reserved author-draft questions unscored. 275 repeated query-method evaluations, not independent observations.

| Method | Returned precision | P@3 | Recall@3 | MRR@3 | Unsupported abstention | Answerable abstention |
|---|---:|---:|---:|---:|---:|---:|
| BM25 | 43.3% | 35.6% | 86.7% | 83.3% | 30.0% | 13.3% |
| BM25 coverage 0.5 | 10.0% | 4.4% | 13.3% | 13.3% | 90.0% | 86.7% |
| Word TF-IDF | 43.3% | 35.6% | 86.7% | 83.3% | 30.0% | 13.3% |
| Character TF-IDF | 37.8% | 37.8% | 90.0% | 85.6% | 0.0% | 0.0% |
| LSA-8 | 31.1% | 31.1% | 80.0% | 71.1% | 30.0% | 13.3% |
| LSA-8 gated 0.20 | 31.1% | 31.1% | 80.0% | 71.1% | 30.0% | 13.3% |
| Hybrid BM25+LSA | 31.1% | 31.1% | 80.0% | 83.3% | 30.0% | 13.3% |
| Hybrid BM25+char | 37.8% | 37.8% | 90.0% | 90.0% | 0.0% | 0.0% |
| Pretrained dense forced | 44.4% | 44.4% | 100.0% | 96.7% | 0.0% | 0.0% |
| Pretrained dense gated 0.35 | 65.6% | 42.2% | 96.7% | 96.7% | 80.0% | 0.0% |
| Hybrid BM25+dense | 53.3% | 42.2% | 96.7% | 96.7% | 30.0% | 0.0% |

## Method and limitations

Word TF-IDF uses sublinear term frequency, smoothed IDF and cosine normalization. Character TF-IDF uses within-token 3–5 character n-grams. LSA projects normalized word TF-IDF into eight corpus-derived SVD dimensions; it is not a pretrained language model. RRF fuses top-ten candidates with rank constant 60. Gates 0.20 (LSA) and 0.35 (optional dense) are illustrative, not calibrated. All return at most three passages. Empty returned precision is zero. All metrics use the R1 author-assigned evidence labels; unsupported abstention measures empty results, not correct factual generation. No threshold or method is adopted.

Pretrained model executed: True. No reserved query was embedded or scored. All passages are indexed; the split is by query domain, not unseen documents. Small fictional corpus and shared author labels preclude confirmatory inference or claims of deployment effectiveness. No LLM generation or real user performance tested.
