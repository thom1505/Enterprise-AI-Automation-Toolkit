# Bridgewell Digital Inclusion Research

## R7c verified computational research

This publication candidate contains the original
research outputs, frozen inputs, executable code
and computational verification reports.

## Principal findings

- Linear drift achieved the lowest MAE.
- Fixed ridge achieved the lowest RMSE.
- Geographic holdout reduced random forest accuracy.
- Crossed-cluster intervals included zero for
  ridge versus drift.

## Reproduction

Use a separate copy of this package and the
recorded Python environment.

Set BRIDGEWELL_R7C to the package root and run:

    python -B run_r7c_robustness.py

The script creates a new robustness_results folder.

## Research status

Computational execution: PASS
Output reconstruction: PASS
Same-environment replay: PASS

Independent external replication: Outstanding
Formal literature comparison: Outstanding
Publication approval: Pending

This is exploratory retrospective research,
not a causal study or production certification.
