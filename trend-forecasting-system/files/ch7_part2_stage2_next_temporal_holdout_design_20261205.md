# Chapter 7 → Part 2 → Stage 2 — Next temporal holdout and training design

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **DESIGN APPROVED — NO RETRAINING EXECUTED**  
Execution type: temporal training-design documentation

## Current evaluation boundary

- SS2025 remains the current training season for `model4_rf_editorial_v1`.
- SS2026 remains the latest out-of-time evaluation season.
- SS2026 must not be added to training while its evaluation report is being used as the current result.

## Next holdout recommendation

Use the next complete editorially validated season after SS2026—preferably **SS2027**—as the next untouched temporal holdout.

If SS2027 data is not available or not complete, retain SS2026 as the holdout and do not claim a new multi-season retraining result.

## Future training design

Once SS2026 labels are resolved and approved:

1. Build a combined training set from SS2025 and SS2026.
2. Keep SS2027 completely excluded from training, threshold selection, calibration, and feature-policy tuning.
3. Train editorial and retail targets separately.
4. Use explicit season/run IDs and NBS mapping versions for every row.
5. Recalculate class balance before fitting.
6. Use class weighting or another approved imbalance treatment.
7. Select thresholds using training-period validation only.
8. Report F1, ROC-AUC, PR-AUC, confusion matrix, calibration, and time-based holdout metrics on SS2027.

## Required gates before retraining

- SS2026 editorial conflicts resolved or formally excluded.
- SS2026 unresolved NBS policy finalized.
- One-row-per-authoritative-color outcome dataset rebuilt.
- Feature and outcome run lineage frozen.
- Future holdout season confirmed.
- Retail training remains conditional on an approved retail outcome dataset.

## Decision

The next temporal holdout is the next complete season, preferably SS2027. No model retraining, threshold selection, or artifact replacement occurred in this stage.

## Next action

Proceed to Chapter 7 → Part 2 → Stage 3 to approve the model version, target policy, and feature contract for a future retraining run.
