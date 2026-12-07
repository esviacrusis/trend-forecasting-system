# Chapter 6 → Part 3 → Stage 0 — SS2025-to-SS2026 temporal holdout

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS — TEMPORAL SEPARATION CONFIRMED**  
Execution type: read-only artifact, dataset, and lineage review

## Temporal design

| Role | Season/year | Reference |
|---|---|---|
| Training | Spring 2025 | `model4_rf_editorial_v1` trained artifact |
| Testing/evaluation | Spring 2026 | Feature run `83204b96-7128-4dc4-9c58-89a923f6488e` |
| Prediction run | Spring 2026 | `674dbba9-0931-49ec-8617-7460703f76e7` |
| Feature window for test | 2025-08-01 through 2025-11-30 | Frozen Chapter 4 contract |
| Editorial outcome window | 2026-01-01 through 2026-07-31 | Frozen Chapter 6 Part 2 scope |

## Verification

- The selected editorial artifact is `model4_rf_editorial_v1` with target `editorial_label`.
- The artifact records a single-year SS2025 MVP training method with 80 training rows.
- The SS2026 predictions were generated from a separate Spring 2026 feature run.
- The SS2025 training and SS2026 evaluation seasons are distinct.
- The SS2026 evaluation dataset contains no same-season training rows.
- Retail outcomes remain deferred and are excluded from this editorial holdout.

## Limitation

This is a valid one-season temporal holdout, but it is not a multi-season generalization study. The artifact reports no F1 or ROC-AUC training holdout metrics because its training set contains only one season. The SS2026 metrics are partial because of NBS conflicts, unresolved mappings, and feature-unlinked colors.

## Decision

The SS2025-to-SS2026 separation is approved for out-of-time editorial evaluation. Proceed with target-specific metrics using the documented 48-row conflict-free linked evaluation set and clearly label the result as partial.

## Next action

Proceed to Chapter 6 → Part 3 → Stage 1 for final editorial out-of-time metrics, including F1, ROC-AUC, PR-AUC, accuracy, precision, recall, balanced accuracy, and calibration where sufficient labels exist.
