# Independent review request — R10

## Purpose

Request substantive criticism before conference submission. Reviewers should be independent of the implementation team and disclose any collaboration, commercial interest or other conflict. Do not represent this checklist as review already obtained. A reviewer may mark an item PASS, REVISE, or NOT ASSESSED and provide precise evidence and suggested remediation.

## Reproducible evidence and review questions

| Item | Evidence to inspect | Reviewer acceptance criterion | Status |
|---|---|---|---|
| Scientific contribution | R10 manuscript, R8 manuscript template and cited comparator | The applied benchmarking question is distinct enough for the intended venue; no claim of first global method or new algorithm | Open |
| Literature | Targeted narrative review, not systematic; references and comparator | Check identifiers, scope, relevance and whether important regional comparisons are missing | Open |
| Outcome | WDI IT.NET.USER.ZS, ITU provider | The study is expressed as national internet use, not an index of meaningful connectivity | Open |
| Provenance | R8.1 source receipt, original raw hashes, output manifest | Exact frozen files available and attributable; observation/revision limitations described | Open |
| Eligibility | Coverage table and raw source | Consecutive target/lag eligibility, explicit excluded cells, no missing-as-zero or imputation | Open |
| Forecast validation | R8 protocol and R8.1 audit | Inspect future-information exclusion, nested splits, held-out countries and time-ordering; verify actual forecast latency assumptions | Open |
| Baselines | Persistence, local drift, other bounded/pooled rules | Compare equivalent information sets; justify three-year window and discuss missing longer-history benchmarks | Open |
| Dependence | Paired crossed and year-block resampling, training-country deletion | Distinguish conditional fixed-prediction inference from training/measurement uncertainty and avoid independent-record tests | Open |
| External geographic panel | 70/117 eligible targets, 10/13 countries | Same provider and retrospective vintage clearly identified; no external-provider or real-time claim | Open |
| Policy sensitivity | R9 396 diagnostics and 65 omission rows | Verify units, equality rule, denominators, asymmetric costs and exploratory nature | Open |
| Country risk | R9.2 and R10 exact regret | Confirm equal-country vs worst-country metric and exact endpoint calculation; small regret differences not treated as significant | Open |
| Software | R10 audit, unit tests, Node test, earlier full replay | Re-run in another environment; no unexplained discrepancy; distinguish simulation and real browser checks | Open |
| Accessibility | Updated risk slider, responsive controls, optional browser acceptance | Verify keyboard navigation, labels, live announcements, contrast, overflow at 320–390px, and assistive technology before production claims | Open |
| Ethics and authority | Data terms, original public manuscript, AI-use disclosure | Actual authors approve claims, author order, affiliations, funding/COI, licences and venue-specific disclosures | Open |
| Deployment | R3/R4 portfolio and real pilot plan | No claim of a live client deployment or ITU endorsement solely from this benchmark | Open |

## Revision record template

| ID | Independent reviewer comment (verbatim or agreed paraphrase) | Severity | Source/section | Response and commit | Verified by | State |
|---|---|---|---|---|---|---|
| REV-001 | Pending reviewer assignment | — | — | — | — | Open |

Recommended reviewer expertise: forecasting/statistics; digital inclusion and Caribbean/SIDS measurement; research software/reproducibility. Ask reviewers to inspect evidence independently, not merely endorse a score. Do not invent reviewer identities or completed reviews.

## Literature follow-up

R10 rechecked these three foundations on 18 December 2026:

- World Bank WDI metadata, [IT.NET.USER.ZS](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/IT.NET.USER.ZS): annual population-level internet-use measure, ITU provider. This does not verify every frozen data point or every country methodology.
- ITU [Universal and meaningful connectivity](https://www.itu.int/itu-d/sites/projectumc/aboutumc/): the six dimensions establish why internet use alone is incomplete.
- Hyndman and Athanasopoulos, [Forecasting: Principles and Practice, 3rd ed., forecaster's toolbox](https://otexts.com/fpp3/toolbox.html): comparison against simple forecasts and temporal forecast evaluation; not empirical evidence for these countries.

These checks are targeted, not an exhaustive search or a bibliometric claim. Before submission, search Crossref, Google Scholar, Scopus or Web of Science where access permits for combinations of "internet use" / "internet adoption", "forecasting", "SIDS", "Caribbean", "Pacific", "diffusion" and "out-of-sample". Log exact database, search date, query, counts, inclusion/exclusion decisions, identifiers, outcome definition, prediction horizon, validation design and comparator set. Include research with unfavourable results, not only supportive studies. Confirm the current conference's author guide, anonymous review requirements, public preprint rules, page/figure limits, AI disclosure and publication rights. No venue selected yet.

## Release gates

A review draft may be shared with independent reviewers now. Conference submission requires actual author approval, correction of material review concerns, venue-specific requirements, complete affiliations/author order and legally compliant data attribution. A review receipt is not acceptance. Prospective and independent-source studies may strengthen a later paper even if the retrospective paper is submitted first, provided limitations remain explicit.
