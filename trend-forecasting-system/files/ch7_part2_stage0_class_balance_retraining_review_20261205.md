# Chapter 7 → Part 2 → Stage 0 — Class balance and retraining review

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **RETRAINING DEFERRED — EVIDENCE INSUFFICIENT**  
Execution type: read-only class-balance and model-governance review

## Class balance

| Dataset | Rows | Positive | Negative | Positive rate |
|---|---:|---:|---:|---:|
| SS2025 editorial training | 80 | 5 | 75 | 6.25% |
| SS2026 conflict-free evaluation | 48 | 19 | 29 | 39.58% |

The SS2025 editorial artifact was trained on a strongly imbalanced one-season target. The SS2026 evaluation subset has a materially different positive rate, and its denominator is partial because NBS conflicts, unresolved mappings, and unlinked colors were excluded.

## Current model status

- Artifact: `model4_rf_editorial_v1`.
- Training season: SS2025 only.
- Time-based training holdout: unavailable in the training artifact.
- SS2026 out-of-time ROC-AUC: 0.514 on 48 rows.
- SS2026 out-of-time F1: 0.000 at the 0.50 threshold.
- No SS2026 retail outcome is available for retraining or retail evaluation.

## Retraining decision

Do not retrain the production or research artifact at this stage. The current SS2026 evaluation is useful for diagnosis, but it is not a sufficient basis for a new model because:

- only one training season is available;
- SS2025 has only five editorial positives;
- SS2026 labels are partial and conflict-filtered;
- the positive-rate shift is substantial; and
- retail outcomes remain unavailable.

## Recommended retraining requirements

Before retraining, assemble at least one additional fully linked season with:

- complete article-universe review;
- resolved or explicitly NULL NBS mappings;
- both editorial classes under the approved policy;
- season-specific feature and prediction lineage; and
- a time-based holdout design that leaves the latest season untouched for evaluation.

Class weighting, threshold selection, calibration, and PR-AUC should be reviewed during retraining because the SS2025 training class balance is substantially different from SS2026.

## Decision

The existing editorial model remains a research-only artifact. The proxy remains a comparison baseline. No retraining, threshold adjustment, or production promotion is authorized by this stage.

## Next action

Proceed to Chapter 7 → Part 2 → Stage 1 to decide whether SS2026 may be added to a future training set after its outcome-label limitations are resolved.
