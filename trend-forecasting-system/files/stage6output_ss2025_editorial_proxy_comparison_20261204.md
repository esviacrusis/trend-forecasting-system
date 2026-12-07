# Stage 6 Output — SS2025 Editorial Model vs Proxy Comparison

**Stage:** 6 — Compare supervised editorial model with proxy baseline  
**Date:** 2026-12-04  
**Status:** COMPLETE — comparison output only  
**Database writes:** None  
**Model training:** None during this stage

## Artifacts compared

| Model | Artifact | Target |
|---|---|---|
| Editorial supervised model | `artifacts/trend_model_editorial_ss2025_20261204.joblib` | `editorial_label` |
| Proxy baseline | `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib` | Composite proxy label |

## Comparison result

| Measure | Editorial model | Proxy baseline |
|---|---:|---:|
| Rows scored | 80 | 80 |
| Predicted positives at probability >= 0.5 | 5 | 24 |
| Reference editorial positives | 5 | 5 |
| Descriptive precision | 1.0000 | 0.0417 |
| Descriptive recall | 1.0000 | 0.2000 |
| Descriptive F1 | 1.0000 | 0.0690 |

Prediction agreement was **53 of 80 rows (66.2%)**.

## Interpretation

These metrics are descriptive only. The editorial model was trained on the same 80 rows used for this comparison, so the editorial-model metrics are in-sample and must not be interpreted as out-of-sample performance. The proxy is retained as the baseline comparison model.

The editorial model predicts the governed editorial outcome. The proxy predicts the earlier composite proxy label. They answer different questions and should not be treated as interchangeable targets.

## Limitations

- Only SS2025 is available; no time-based holdout exists.
- The editorial target contains only 5 positive rows and 75 negative rows.
- Retail training remains blocked because retail labels contain only class `1`.
- No combined editorial/retail target was created.
- Feature-leakage risk remains documented and accepted for this research run.

## Output

`files/stage6output_ss2025_editorial_proxy_comparison_20261204.csv`

The CSV contains row-level probabilities, predictions, and agreement indicators. No database or feature-table writes were performed.
