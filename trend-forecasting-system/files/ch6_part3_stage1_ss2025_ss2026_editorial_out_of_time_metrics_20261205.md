# Chapter 6 → Part 3 → Stage 1 — SS2025-to-SS2026 editorial out-of-time metrics

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH COVERAGE LIMITATIONS**  
Execution type: read-only temporal evaluation

## Evaluation design

- Training season: **SS2025**
- Evaluation season: **SS2026**
- Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`
- Prediction run: `674dbba9-0931-49ec-8617-7460703f76e7`
- Model: `model4_rf_editorial_v1`
- Target: `editorial_label`
- Evaluation rows: **48**
- Actual positives: **19**
- Actual negatives: **29**

## Confusion matrix

| | Predicted 0 | Predicted 1 |
|---|---:|---:|
| Actual 0 | 29 | 0 |
| Actual 1 | 19 | 0 |

## Metrics

| Metric | Value |
|---|---:|
| F1 | 0.000000 |
| ROC-AUC | 0.513612 |
| PR-AUC | 0.521410 |
| Accuracy | 0.604167 |
| Precision | 0.000000 |
| Recall | 0.000000 |
| Balanced accuracy | 0.500000 |
| Brier score (lower is better) | 0.305658 |
| Log loss (lower is better) | 0.925799 |

## Interpretation

At the configured 0.50 threshold, the model predicted every evaluated color as negative. Consequently, F1, precision, and recall are zero, while accuracy reflects the negative-class share. ROC-AUC and PR-AUC evaluate the continuous probability ranking rather than the thresholded labels.

The Brier score and log loss provide probability-quality measures; they should be interpreted cautiously because the evaluation set is small and partially selected.

## Coverage limitations

- Metrics use 48 conflict-free linked colors, not the full 236-color SS2026 universe.
- Sixteen NBS colors with conflicting source labels were excluded rather than assigned an arbitrary tie-break label.
- Forty-one unresolved-NBS source rows and nine approved NBS colors absent from the SS2026 feature run were excluded.
- No SS2026 retail metrics are available.
- This is one temporal holdout season, not a multi-season generalization evaluation.

## Decision

These are the approved partial SS2025-to-SS2026 editorial out-of-time measurements. They are not production-readiness evidence. Continue to Chapter 6 → Part 3 → Stage 2 for target-specific error analysis and explicit retail-metric unavailability.
