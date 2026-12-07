# Chapter 8 → Part 2 → Stage 3 — SS2026 Editorial Metric-Eligible Set

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — metric-eligible staging set created  
**Execution type:** Read-only staging output  
**Database writes:** None  
**Model retraining:** None  
**Prediction changes:** None

## 1. Linkage method

The approved fallback key was applied:

```text
color_id + season + year
```

The source `SS2026` season label was normalized to `Spring` at the engineered-feature and prediction grain.

## 2. Output files

Metric-eligible rows:

[Download the 159-row metric-eligible CSV](</Users/eric/Documents/CSUEB%20Subjects/2026%20Spring/BAN%20693%20Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch8_part2_stage3_ss2026_editorial_metric_eligible_20261206.csv>)

Full linkage audit, including unmatched rows:

[Download the linkage-audit CSV](</Users/eric/Documents/CSUEB%20Subjects/2026%20Spring/BAN%20693%20Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch8_part2_stage3_ss2026_editorial_linkage_audit_20261206.csv>)

The staging script is:

```text
scripts/ch8_part2_stage3_build_ss2026_editorial_metric_set.py
```

## 3. Metric-eligible dataset

| Measure | Result |
|---|---:|
| Source SS2026 editorial rows | 183 |
| Matched rows | 159 |
| Unmatched rows | 24 |
| Match coverage | 86.9% |
| `editorial_label = 1` | 56 |
| `editorial_label = 0` | 103 |
| NULL labels in eligible set | 0 |
| Prediction rows in eligible set | 159 |
| Positive binary predictions | 0 |
| Negative binary predictions | 159 |

The 159 matched rows contain both editorial classes and are eligible for binary metrics, subject to the final coverage and linkage limitation review.

## 4. Excluded audit rows

The 24 unmatched editorial rows were not included in the metric-eligible file. They remain in the linkage-audit CSV and must not be assigned to another color or prediction row without evidence.

## 5. Validation boundary

This stage created staging files only. It did not:

- insert SS2026 labels into `editorial_ground_truth`;
- update `model_predictions`;
- modify `engineered_features`;
- retrain the Random Forest; or
- calculate confusion matrices or performance metrics.

## 6. Stage decision

The metric-eligible set is ready for performance calculation using the 159 matched rows. All results must disclose that 24 of the 183 editorial source rows were excluded because they did not match the SS2026 prediction/feature key.

Proceed to:

```text
Chapter 8 → Part 3 → Stage 0 — Generate confusion matrices
```
