# Chapter 8 → Part 2 → Stage 3 — SS2026 NBS-Corrected Metric-Eligible Set

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — conservative conflict policy applied  
**Execution type:** Read-only NBS-based staging output  
**Database writes:** None  
**Model retraining:** None  
**Prediction changes:** None

## 1. Policy applied

The approved policy was:

```text
Conflicting canonical NBS color → editorial_label = NULL
```

Source terms were first grouped by canonical database NBS identity. A canonical color was retained for binary metrics only when all mapped source terms had the same editorial label.

## 2. Output files

[Download the corrected metric-eligible CSV](</Users/eric/Documents/CSUEB%20Subjects/2026%20Spring/BAN%20693%20Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch8_part2_stage3_ss2026_editorial_nbs_metric_eligible_20261206.csv>)

[Download the corrected NBS linkage-audit CSV](</Users/eric/Documents/CSUEB%20Subjects/2026%20Spring/BAN%20693%20Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch8_part2_stage3_ss2026_editorial_nbs_linkage_audit_20261206.csv>)

The generating script is:

```text
scripts/ch8_part2_stage3_build_ss2026_editorial_nbs_metric_set.py
```

## 3. Corrected linkage results

| Result | Count |
|---|---:|
| SS2026 source rows | 183 |
| Canonical NBS groups | 98 |
| Conflict groups set to NULL | 22 |
| Groups with no matching SS2026 prediction | 13 |
| Metric-eligible canonical colors | 63 |
| Editorial positives in eligible set | 21 |
| Editorial negatives in eligible set | 42 |
| NULL labels in eligible set | 0 |

The metric-eligible coverage is:

```text
63 / 98 canonical NBS groups = 64.3%
```

The 22 conflict groups and 13 no-prediction groups remain in the audit CSV and are excluded from binary metrics.

## 4. Interpretation

This corrected output is at the model’s canonical NBS color grain. It no longer uses the workbook’s legacy numeric `color_id` as the identity key. Each eligible row includes:

- canonical database `color_id`;
- canonical NBS number and name;
- source color IDs and aliases;
- source article references;
- editorial label;
- prediction probability and binary prediction; and
- the NBS-based linkage method.

## 5. Validation boundary

This stage created staging CSV files only. It did not:

- insert SS2026 labels into `editorial_ground_truth`;
- update `model_predictions`;
- modify `engineered_features`;
- retrain the Random Forest; or
- calculate accepted performance metrics.

## 6. Stage decision

The corrected 63-row metric-eligible set is ready for confusion-matrix calculation. All metrics must disclose that 22 canonical colors were excluded because of conflicting source labels and 13 were excluded because no matching SS2026 prediction row existed.

Proceed to:

```text
Chapter 8 → Part 3 → Stage 0 — Generate confusion matrices
```
