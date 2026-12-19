# R11 — Prospective validation infrastructure

R11 implements the evaluation design proposed in R10. It does **not** add real prospective observations or change the R10 retrospective estimates. The demonstration is explicitly fictional. It is intended to make a future independently reviewed experiment executable rather than to establish predictive superiority.

## What is frozen

Before the target calendar year begins, register the scheduled country set, issue date, coverage threshold, evaluation cutoff, indicator, comparator methods and primary loss. Save dated source bytes and a normalized snapshot of observations actually available at issue time. A SHA-256 manifest binds the protocol, inputs, eligibility, predictions and engine code. A separately published, independently dated reference to the manifest is necessary for prospective evidence; a local file or self-reported timestamp does not establish temporal priority.

Only eligible countries with three consecutive non-null prior observations within the protocol's maximum age are predicted. The three fixed baselines are persistence, extrapolation of the most recent annual change, and extrapolation of the average of the last two annual changes. Extrapolation uses the actual target-minus-last-observation horizon, not merely the calendar issue-to-target difference. Predictions are clipped to 0–100 percent. All methods share the same eligible denominator. The original scheduled set remains the coverage denominator.

At the cutoff, record the earliest published outcome vintage and every revision available through the cutoff. The engine scores first against latest declared vintage separately on the same matched country set, reports percentage-point MAE, RMSE, signed bias (forecast minus observation), maximum absolute error and revision sensitivity. A missing outcome is not zero. No method is automatically adopted. No inference of policy impact, subgroup inclusion or model superiority is made.

## Reproduce the fictional demonstration (Python 3.10+)

From this directory in PowerShell:

```powershell
python -m unittest discover -s . -p "test_prospective.py" -v
$Run = Join-Path $env:TEMP ("Bridgewell_R11_" + [guid]::NewGuid())
python demo/make_demo.py --out $Run
$Hash = (Get-Content (Join-Path $Run "anchor.txt") -Raw).Trim()
python prospective.py verify --freeze "$Run/freeze" --score "$Run/score" --expected-sha256 $Hash
```

The checked-in fictional run is under `results/synthetic_run`. It demonstrates 12 predictions, four eligible countries out of six scheduled and three matched fictional outcomes. Its 70% threshold is an illustrative design choice, not a recommended policy target. Scoring coverage is 50%, so its coverage gate is **INSUFFICIENT**. The fictional issue year is 2029 and target year 2030; these are scenario dates, not claims about real published data.

## Future real study

1. Scientists and independent reviewers finalize the protocol and data definition before looking at targets. Set `mode` to `real_candidate`; register country codes and dates, and place the proposed protocol under version control.
2. Archive the provider's original response and dated availability evidence. Independently reconcile the normalized history to the raw records, including revisions, missing values, definitions and country identifiers. Use the synthetic inputs only as schema examples; never relabel fictional data.
3. Run `python prospective.py freeze --protocol protocol.json --history history.json --history-raw history.raw --out frozen`. Keep its output immutable. Publish the manifest hash with a separately dated, publicly verifiable external registration before the target year starts. Ensure the declared issue date represents the actual operation, not a reconstructed historical date.
4. After the precommitted cutoff, preserve outcome raw bytes and documented release/revision evidence. Reconcile first and latest vintages against original provider records. Do not look at targets before registering forecasts. For example, run `python prospective.py score --freeze frozen --outcomes outcomes.json --outcome-raw outcomes.raw --expected-sha256 <registered-hash> --anchor-ref <registered-https-reference> --anchor-published-at <registered-UTC-timestamp> --out scored` with actual verified values.
5. Run `python prospective.py verify --freeze frozen --score scored --expected-sha256 <registered-hash>`. Have an external reviewer check the registration, data provenance, code, method definitions, exclusions, reconciliation, and independently rerun results; use SOURCE_REVIEW_TEMPLATE.md. Do not describe the run as verified until this review is complete.

The engine intentionally cannot authenticate external timestamps, independently establish source publication dates, validate the declared mapping from normalized rows to raw source records, or sign off human review. The real-candidate result always says UNVERIFIED_PROSPECTIVE_CANDIDATE. The scorer will also accept a supplied reference that is not independently verifiable; external verification is a mandatory separate step. A second portal hosting the same underlying indicator provider is not independent measurement. The software does not implement retrieval of real provider vintages, ML retraining, confidence intervals, or live decision approval. Preserve R10 as the original retrospective work.
