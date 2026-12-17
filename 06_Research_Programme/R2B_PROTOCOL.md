# R2b — retrieval and fusion development study

17 December 2026. Exploratory protocol and implementation record, not preregistered. The R1/R2a corpus and question split are unchanged. All 32 passages are indexed. Only 25 development queries are scored (15 answerable, 10 unsupported); the 15 visible reserved queries are left unscored. No confirmatory statistical claim or winning method is selected. See [R2b report](results_R2b/REPORT.md).

The research question is whether low-cost retrieval representations or rank fusion offer useful evidence coverage without excessive irrelevant results. Compare BM25, coverage-gated BM25, word TF-IDF, character TF-IDF, LSA-8 with and without a 0.20 cosine gate, and BM25/LSA or BM25/character fusion. The eight latent dimensions reflect the eight corpus domains as an exploratory design choice. The two hybrid methods fuse available positive-score candidates up to depth ten with RRF constant 60; final results are top three. A gate on one candidate source does not gate the combined output. Report all metrics and failure cases; compare on paired questions, not on 200 independent samples. No tuning on reserved questions. The R1 gold labels are author-assigned sufficient evidence, not independently judged exhaustive relevance.

## Pretrained semantic comparison — planned execution

A separate optional `--model-dir` mode adds a CPU sentence-transformer, forced dense retrieval, dense cosine >0.35 and BM25+dense fusion. Model weights must be obtained from a trusted, verified release (suggested model: sentence-transformers/all-MiniLM-L6-v2), stored in a private runtime directory and checked before execution. Record the exact model revision and model-file hashes, installed package versions, and model license. The code uses local files only and disables remote custom code. Do not load untrusted models. Do not commit model weights or the Python environment. The illustrative dense gate is not a calibrated probability. No pretrained embedding run has been performed in this release; LSA is corpus-derived, not neural semantic retrieval. No generative AI is implemented. Before comparing held-out results, obtain independent new questions and labels, freeze methods and thresholds, and predefine evaluation and uncertainty reporting.

## References and rationale

- Manning, Raghavan and Schütze (2008), *Introduction to Information Retrieval*, chapter 18, latent semantic indexing: https://nlp.stanford.edu/IR-book/html/htmledition/latent-semantic-indexing-1.html
- Cormack, Clarke and Büttcher (2009), Reciprocal rank fusion outperforms Condorcet and individual rank learning methods: https://doi.org/10.1145/1571941.1572114
- Suggested pretrained encoder model card: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2

The results are not evidence of institutional deployment, cost savings, user adoption or organizational performance. Keep the four-workstream consultancy delivery matrix and research protocol as the overarching scope. Digital inclusion, cybersecurity and innovation work samples remain separate from the AI retrieval experiment and require independently sourced evidence and real delivery validation.
