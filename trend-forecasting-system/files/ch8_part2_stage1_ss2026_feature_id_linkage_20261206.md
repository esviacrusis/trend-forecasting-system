# Chapter 8 → Part 2 → Stage 1 — SS2026 Exact `feature_id` Linkage

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** BLOCKED — no SS2026 exact linkage available  
**Execution type:** Read-only linkage audit  
**Database writes:** None  
**Model retraining:** None

## 1. Required exact linkage

The approved exact linkage is:

```text
editorial_ground_truth.feature_id = engineered_features.feature_id
```

This preserves the forecast feature row, season/year, source run, and editorial outcome at one identifiable feature grain.

## 2. Findings

| Check | Result |
|---|---:|
| Current `editorial_ground_truth` rows linked to `engineered_features` | 5 |
| Years represented in current exact links | 2025 only |
| Current SS2026 exact links | 0 |
| Frozen SS2026 prediction rows | 236 |
| `feature_id` column in `model_predictions` | Not present |
| `feature_id` column in approved SS2026 workbook | Not present |
| Database writes | None |

The approved SS2026 workbook contains `color_id`, season/year, labels, article references, and NBS mapping fields, but it does not contain `feature_id`. The current database editorial table contains only five SS2025 positive rows, all linked to SS2025 engineered features.

## 3. Linkage decision

No SS2026 exact feature-level links can be created in this stage.

It would be incorrect to claim that the 183 SS2026 source rows have already been linked to the 236 SS2026 predictions. The required feature-level identifier is absent from both the prediction table and the approved editorial workbook.

## 4. What is needed before proceeding

One of the following governed actions is required:

1. Stage or ingest SS2026 editorial labels with a valid `feature_id` generated from the SS2026 engineered-feature run; or
2. Approve a controlled fallback linkage using `color_id + season + year`, after checking that the key is unique on both sides and recording the fallback lineage.

The fallback must not silently replace the preferred feature-level key. It must be marked as a lower-confidence linkage and retain the original article and NBS evidence.

## 5. Stage outcome

| Outcome | Status |
|---|---|
| Exact SS2026 feature linkage | Blocked |
| SS2026 metric eligibility | Not created |
| Confusion matrix | Not calculated |
| Model retraining | Not authorized or performed |
| Source data changed | No |

## 6. Next action

The next valid action is to approve and execute the SS2026 editorial-label staging/linkage step. Chapter 8 → Part 2 → Stage 2 should not be treated as complete until either feature-level linkage is created or the fallback key is formally approved and validated.
