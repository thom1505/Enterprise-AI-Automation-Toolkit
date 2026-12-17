# Research protocol v0.1 | Accountable institutional digital transformation

Prepared 17 December 2026. Draft protocol created alongside the first expanded exploratory run, not a preregistration. Target: ACM SIGMIS CPR 2027 Global Engagement Track (https://sigmis.org/cpr/). Proposed submission: research-in-progress if independent evaluation cannot be completed; full paper only if evidence warrants it. Deadline February 7, 2027; SEED deadline March 28, 2027. Confirm conference originality, anonymity, AI disclosure and artifact policies before submission; do not publish an identifiable manuscript or link to identifying artifacts in a double-anonymous submission if prohibited.

## Scope and design

Design science: identify institutional needs and constraints; specify artifact design requirements; implement and demonstrate; evaluate; communicate. Bridgewell is an initial reference implementation, not a representative sample of Caribbean organizations. Four consulting workstreams share evidence provenance, human review, accessibility and reproducible reporting. Keep the paper focused on the trade-off between knowledge coverage and abstention, human accountability and feasible adoption; the other workstreams establish transferability hypotheses, not automatic generalizability.

## Phase R1 — expanded retrieval development experiment

- Corpus: 32 authored synthetic passages across eight domains; query set: 40 author-drafted questions, 25 development and 15 reserved by domain. Index all 32 passages; the domain split is a query split, not an unseen-document experiment. No reserved questions are scored by the program.
- Development: 15 answerable, 10 unsupported. Gold labels identify passages judged sufficient by the author, not exhaustive independently judged relevance. Some cross-domain passages may also be relevant. No assertion of true negatives beyond the synthetic corpus.
- Methods: original v0.1 lexical retrieval, BM25 (k1=1.5, b=0.75), and BM25 with fixed 0.5 normalized distinct-query-token overlap. All top 3. Do not optimize on reserved questions. The public draft reserved labels are visible and NOT an independent or blinded test. Obtain new sealed questions and review before claiming holdout performance.
- Metrics: macro returned precision (empty=0), P@3, recall@3, MRR@3 and answerable abstention across answerable queries; unsupported abstention across unsupported queries. Report denominators and query-level failures. Compare methods on same questions. No inference across organizations from this small corpus. No latency comparisons in this phase.
- Audit: store input hashes, executable source, query-level CSV and summary. Timestamped runs should not overwrite earlier output. Preserve original v0.2 results. Record deviations and any changes in protocol.

## Phase R2 — independent assessment before full paper

Expand licensed/public or authorized document collections across at least three contexts, preserving provenance and data rights. Prepare a development set and genuinely unseen evaluation set with independent contributors; target 150–300 reviewed queries as feasible, not a claim of sample adequacy. Define answerability and passage relevance rubric; two reviewers independently label a sample/all as practical, record agreement and adjudicate disagreements. Keep final test labels under independent custody until retrieval policy and analysis plan are frozen. Include lexical mismatch, partial support, contradictions, policy version conflicts and difficult unsupported queries. Compare lexical, BM25, semantic retrieval and hybrid methods with tuned thresholds on development only. Evaluate fixed held-out results once; report paired differences and appropriate uncertainty with clustering by document/domain when justified. If no independent test can be collected, submit explicitly as exploratory research-in-progress.

## Phase R3 — grounded generation and workflow evaluation

Add one local or approved hosted LLM via documented adapter; freeze model/version, prompt and parameters. Compare retrieval-only, generated answers and abstention-aware generated answers. Review claim-level support, citation correctness, completeness and unsafe action attempts. Document nondeterminism and repeat runs where appropriate. Evaluate human review boundaries through scripted scenarios; actual human performance experiments require ethical approval, consent and institutional permission. Do not infer productivity from a simulated workflow; compare actual baseline task time and quality if approved. Record deployment footprint, resource consumption and limitations. Security tests must include access control, injection resistance, and prevention of unapproved consequential actions.

## Regional grounding and transferability

Review official digital policies and infrastructure indicators for Trinidad and Tobago, Jamaica and Barbados as feasible. Record provenance, indicator comparability and limitations. Document Bridgewell requirements and evaluate at least two contrasting synthetic company configurations as design tests; later obtain authorized client pilot evidence. Avoid sweeping claims about SIDS from a single company. Consult experts for accessible design, cybersecurity and policy relevance. Separate design evidence, actual deployment evidence, and societal outcomes.

## Publication gates

1. Traceability: every result linked to code, data, version and test.
2. Academic: original contribution articulated relative to verified literature; limitations and competing explanations explicit.
3. Evaluation: independent review and held-out data for confirmatory claims; report null or unfavorable results. If incomplete, use research-in-progress format.
4. Governance: no real personal/confidential data in GitHub; appropriate ethics clearance and permission for human research; disclose conflicts and AI assistance according to venue policies.
5. Reproducibility: instructions, dependencies, source/data licenses and expected outputs; review artifacts before public release. No claim of ITU delivery, production deployment or professional experience from these pilots.

## Reviewer procedure

Review each question without seeing algorithm outputs. Confirm if the corpus supports a complete answer; list all relevant passage IDs, mark partial support separately; flag ambiguity and unsupported labels. Record reviewer ID (pseudonym), date, decisions, reasons and adjudication. Freeze the reviewed dataset hash before scoring. Newly sourced questions are required for a genuinely independent test.
