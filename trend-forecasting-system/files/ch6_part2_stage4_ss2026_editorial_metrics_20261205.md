# Chapter 6 → Part 2 → Stage 4 — SS2026 editorial metrics

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH COVERAGE LIMITATIONS**  
Execution type: read-only metric calculation

## Evaluation scope

- Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`
- Prediction run: `674dbba9-0931-49ec-8617-7460703f76e7`
- Model: `model4_rf_editorial_v1`
- Target: `editorial_label`
- NBS reference: `NBS-SP-440`

## Denominator and exclusions

- Metric rows: **48**
- Positive labels: **19**
- Negative labels: **29**
- Conflicting NBS rollups excluded: **16 canonical NBS colors**
- Unresolved-NBS candidate rows excluded: **41 source rows**
- Approved NBS colors not present in the SS2026 feature run: **9**

## Confusion matrix

| | Predicted 0 | Predicted 1 |
|---|---:|---:|
| Actual 0 | 29 | 0 |
| Actual 1 | 19 | 0 |

## Metrics

| Metric | Value |
|---|---:|
| f1 | 0.000000 |
| roc_auc | 0.513612 |
| pr_auc | 0.521410 |
| accuracy | 0.604167 |
| precision | 0.000000 |
| recall | 0.000000 |
| balanced_accuracy | 0.500000 |

## Interpretation

The model produced no positive binary predictions at the 0.50 threshold, so recall, precision, and F1 are zero. ROC-AUC and PR-AUC use the continuous probabilities and therefore provide ranking information despite the absence of positive thresholded predictions.

These are partial SS2026 editorial metrics because unresolved NBS colors, conflicting NBS rollups, and feature-unlinked colors were excluded. They should not be treated as a complete-season performance claim. Retail metrics remain unavailable.

## Next action

Proceed to Chapter 6 → Part 3 → Stage 0 to confirm the SS2025-to-SS2026 temporal holdout design before final out-of-time reporting.
