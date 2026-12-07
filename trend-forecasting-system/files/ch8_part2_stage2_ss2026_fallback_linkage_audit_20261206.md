# Chapter 8 → Part 2 → Stage 2 — SS2026 Fallback Linkage Audit

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — fallback linkage is unique but incomplete  
**Execution type:** Read-only key and coverage audit  
**Database writes:** None  
**Model retraining:** None

## 1. Fallback key tested

```text
color_id + season + year
```

The SS2026 workbook value `SS2026` was normalized to the feature grain `Spring + 2026` for this audit. No records were inserted or updated.

## 2. Uniqueness results

| Dataset | Rows | Unique keys | Duplicate keys |
|---|---:|---:|---:|
| SS2026 editorial workbook | 183 | 183 | 0 |
| SS2026 `engineered_features` | 236 | 236 | 0 |
| Frozen SS2026 `model_predictions` | 236 | 236 | 0 |

The fallback key is unique in each dataset checked.

## 3. Coverage results

| Linkage result | Rows |
|---|---:|
| Editorial rows matched to SS2026 engineered features | 159 |
| Editorial rows unmatched | 24 |
| Editorial rows matched to frozen predictions | 159 |
| Editorial rows with no prediction key | 24 |

Matched coverage:

```text
159 / 183 = 86.9%
```

Unmatched coverage:

```text
24 / 183 = 13.1%
```

## 4. Unmatched color IDs

The following editorial color IDs did not have a matching SS2026 engineered-feature or prediction key:

```text
66, 129, 133, 142, 144, 158, 159, 162, 164, 256, 281,
338, 339, 340, 341, 342, 343, 344, 345, 346, 347, 348, 349, 350
```

These rows must remain unmatched and auditable. They must not be forced into another NBS color or prediction row.

## 5. Linkage decision

The fallback key is structurally safe because it is unique, but it does not provide complete coverage. It can support validation for the 159 matched rows only if the fallback method is formally accepted.

The 24 unmatched rows are excluded from metric calculations until their absence is explained. Possible causes include colors present in the editorial source but absent from the SS2026 runway feature run, color-dimension differences, or source/version differences.

## 6. Stage outcome

| Outcome | Status |
|---|---|
| Fallback key uniqueness | Pass |
| Complete editorial coverage | Fail: 24 unmatched rows |
| Metric-eligible dataset created | No |
| Database ingestion | Not performed |
| Prediction changes | None |

## 7. Next action

Proceed to:

```text
Chapter 8 → Part 2 → Stage 3 — Create the metric-eligible set
```

Stage 3 should use the 159 matched rows, retain the 24 unmatched rows in an audit output, and confirm the resulting positive/negative label balance before calculating metrics.
