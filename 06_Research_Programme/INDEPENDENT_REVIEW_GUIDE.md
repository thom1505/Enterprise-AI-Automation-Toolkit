# Independent evaluation preparation

This is a procedure for the next research milestone, not a completed review.

1. Recruit an independent domain reviewer and a second reviewer where feasible; agree scope and permissions. Human participant research or collection of personal data requires appropriate institutional and ethics review before proceeding.
2. Supply approved public/licensed or synthetic document sets with passage IDs, but do not supply system predictions. Ask reviewers to independently create natural questions covering direct lookup, paraphrase, multi-passage support, conflicting or obsolete instructions, and unsupported requests with overlapping vocabulary. Do not reuse the 15 publicly visible reserved questions as a blinded test.
3. For each question record answerability, sufficient passages, all additional relevant passages, partial support, rationale and ambiguous cases. Resolve disagreements and record the process. Use pseudonymous reviewer IDs and secure storage; do not publish real participant information.
4. Keep final queries/labels in independent custody. Freeze corpus, ranking configuration, gates, analysis plan, source code and model revision before opening the held-out evaluation. Report denominators, paired failures, uncertainty, and any deviations. No tuning on the final set.
5. Report this work as exploratory unless independent evaluation is actually completed. Separate software acceptance, retrieval evaluation, and human/organizational outcomes.

Suggested label register columns: question_id, corpus_version, question, answerable, sufficient_passage_ids, additional_relevant_ids, partial_support_ids, ambiguity, reviewer_id, rationale, adjudication_status. No real examples are pre-filled.
