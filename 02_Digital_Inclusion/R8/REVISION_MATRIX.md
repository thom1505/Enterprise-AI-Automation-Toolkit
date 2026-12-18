# Conference reviewer response and remaining gates

| Finding | R8 response | Evidence / status |
| --- | --- | --- |
| Weak literature and novelty | Targeted narrative synthesis of 15 verified references; distinctive narrow benchmark; compare directly with Tenzin et al. (2026) without treating their numbers as identical samples. | Addressed for draft; independent subject expert/systematic search pending. |
| External geography | Fixed UN-member Pacific SIDS list (13), official WDI URL, complete-grid checks, source receipt, strict Caribbean-only training/tuning, predefined primary contrast. | Protocol + tested acquisition/analysis code delivered; **external evaluation not executed** due access failure. |
| Weak baselines | 11 methods, local/mean/damped/logit/Gompertz trends plus fixed and tuned ridge/forest. | Actual Caribbean run; data and methodology retained. |
| Dependence and uncertainty | Paired crossed IID year vs circular year blocks (length 2/3); 10,000 replicates each; refit ridge omitting one training country; tail errors and practical margin. | Executed, sensitivity not full joint refit bootstrap. |
| Missing data / vintage | Country-year eligibility grid and source hash; no imputation; latest-revised data caveat. | Executed; vintage validation remains pending. |
| Scientific writing | Expanded conference review draft with methods, numerical tables, four key figures, references, data/AI disclosures. | 12-page PDF; specific venue formatting, author approval and human peer review pending. |
| Dashboard presentation | Full country labels, count distinct observations vs prediction records, loss explanation, ties, missing-data handling, accessible result table, explicit external status. | 600/600 simulated JavaScript filter tests; responsive/assistive technology in actual browser not certified. |
| Reproducibility and publication | All fixed methods agree with R7c within 9.88e-13 pp, source/parser unit tests, result manifests, validation script and new versioned folders. | Executed; private external review before publication; GitHub publication requires installer or explicit approval. |

## Human reviewer checklist
- Confirm research question and genuine contribution relative to the latest SIDS/forecasting research; broaden systematic search and resolve any close comparator.
- Independently inspect data provenance, lag construction, model split boundaries, and uncertainty assumptions; review missingness and practical margin.
- Evaluate untouched Pacific data per locked protocol, preferably followed by an independent-source national statistics comparison and prospective vintage test.
- Select a named conference, check its live scope, word/page format, anonymisation, public-preprint/overlap rules and AI disclosure.
- Verify authorship, affiliation, contributions, conflicts, data terms/code licence, reproducibility statement and cite ITU. The AI assistance statement is a draft requiring human accuracy.
- Do not submit or assert acceptance until these items are addressed.
