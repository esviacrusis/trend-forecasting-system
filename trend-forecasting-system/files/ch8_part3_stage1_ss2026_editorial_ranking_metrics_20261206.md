# Chapter 8 → Part 3 → Stage 1 — SS2026 Editorial Ranking Metrics

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** BLOCKED — color identity mismatch discovered before metric acceptance  
**Execution type:** Read-only metric attempt and lineage audit  
**Database writes:** None  
**Model retraining:** None

## 1. Intended calculation

This stage was intended to calculate metrics for the 159-row matched set from:

```text
files/ch8_part2_stage3_ss2026_editorial_metric_eligible_20261206.csv
```

The planned comparison was:

```text
probability_high_impact → editorial_label
```

with binary predictions evaluated at the model threshold of `0.5`.

## 2. Blocking identity finding

The fallback linkage used the numeric key:

```text
color_id + season + year
```

However, the source workbook and database `colors` table use different numeric color-ID assignments. The read-only comparison found:

| Check | Result |
|---|---:|
| SS2026 source color IDs | 183 |
| Source IDs found in database `colors` | 169 |
| Name mismatches among overlapping IDs | 169 |
| Example source ID 1 | Black |
| Database color ID 1 | Vivid pink |

This means a numeric `color_id` match can associate an editorial label with the wrong canonical color. The 159-row metric file must therefore be treated as a diagnostic output only, not as a valid evaluation dataset.

## 3. Preliminary calculation — not accepted as validation

Before the identity mismatch was detected, the provisional numeric-key calculation produced:

| Metric | Provisional value | Status |
|---|---:|---|
| Accuracy | 64.78% | Do not use |
| Misclassification rate | 35.22% | Do not use |
| F1 | 0.000000 | Do not use |
| ROC-AUC | 0.455270 | Do not use |
| PR-AUC | 0.380353 | Do not use |
| Brier score | 0.282763 | Do not use |
| Top-7 precision | 57.14% | Do not use |
| Top-10 precision | 40.00% | Do not use |

These values are retained for traceability only. They must not be reported as SS2026 model-performance results.

## 4. Required correction

The editorial source must be remapped to the database canonical color dimension using authoritative NBS identity fields, preferably:

```text
editorial source nbs_number
        → colors.iscc_nbs_number
```

with validation using:

```text
iscc_nbs_level1
iscc_nbs_level2
iscc_nbs_level3
```

The corrected process must:

1. match the SS2026 editorial source to canonical NBS identity;
2. resolve the corresponding SS2026 feature and prediction row;
3. retain the original source color name and NBS evidence;
4. recalculate matched and unmatched coverage; and
5. rebuild the metric-eligible file before calculating metrics again.

## 5. Stage decision

| Outcome | Status |
|---|---|
| Ranking metrics | Blocked |
| Provisional values | Not valid for reporting |
| Color-ID linkage | Rejected for validation |
| NBS-based correction required | Yes |
| Database writes | None |

No accepted ROC-AUC, PR-AUC, F1, accuracy, or Top-K result exists from this stage.

## 6. Next action

Return to the linkage process and create a governed NBS-based correction before resuming Chapter 8 → Part 3 → Stage 1. The current numeric-key metric file should be retained only as an audit artifact and must not be used for model conclusions.
