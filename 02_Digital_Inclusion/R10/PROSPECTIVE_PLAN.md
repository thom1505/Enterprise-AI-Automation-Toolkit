# R11 proposed prospective validation protocol

Status: proposed. Not preregistered, not executed. Author, domain reviewer and data-provider consultation required before locking any decision rule.

## Objective and pre-outcome freeze

Test one-year-ahead internet-use predictions on truly as-of data, separating forecast accuracy from later revisions. Preserve R8.1/R9/R10 as development evidence. Before inspecting evaluation outcomes, lock a timestamped protocol and immutable code/data manifest in a new repository commit or approved external registration. Document what observations were actually available at the forecast cutoff, not simply their reference years.

1. Specify the exact future evaluation year(s), forecast issue date, reporting deadline, country list and minimum coverage before outcome inspection. Do not score any year already visible to analysts.
2. Freeze raw API responses and metadata receipts, including retrieval timestamp UTC, provider, query, returned country-year grid, release/revision status and original bytes/hash. Preserve all versions.
3. Keep a locked simple-baseline panel and pooled/diffusion candidates. Include persistence and local drift, and justify any longer-history baseline. Document missingness and information sets so comparisons are matched. All transformations and tuning must use data actually available at forecast issuance.
4. Generate forecasts and write a cryptographic hash of prediction records before access to evaluation targets. Store code commit, model/parameter provenance, environment, issue timestamp, known lags, and all eligible/ineligible cells. Do not overwrite predictions.
5. Predeclare primary loss (proposal: MAE in percentage points), secondary RMSE, coverage, mean signed error and upper-tail error. Country-risk and asymmetric costs must be elicited or explicitly illustrative and separated from primary confirmatory analysis. Require reviewer agreement on practically important margin and uncertainty strategy before freeze.
6. Predefine handling of delayed/absent outcomes, revised estimates, country exclusions, and ties. Distinguish first-release and revised-vintage scoring. No missing-is-zero or selective omission.
7. For an independent-source comparison, request appropriately attributable national statistical-office or regulator observations with matched definition (recent internet use), population, geography, reference period, denominator and collection methodology. Record mismatch, confidence and missingness; do not pool non-comparable values. Where national evidence is ultimately sourced from the same ITU series, mark it as correlated rather than independent.
8. Re-run computation in a separate environment and invite external reviewer verification. Record discrepancies and limitations. Retain forecasts that were unfavourable.

## Minimum release outputs

- Frozen protocol, source receipts, eligibility/coverage table, versioned predictions and outcome vintages.
- Explicit first-release versus revised-value metrics, matched denominators and uncertainty limitations.
- Independent provider comparison table with concept mapping and unresolved discrepancies.
- Review record and reviewer-approved claims.

Do not describe R11 as validated until meaningful future outcomes arrive and are scored. Do not claim household-level equity, causal impact, or client implementation from national internet use alone. Institutional deployment requires safeguards, approved data governance, stakeholder-defined costs, accessibility testing and an authorised client pilot.
