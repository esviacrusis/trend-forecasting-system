# Chapter 8 → Part 1 → Stage 1 — SS2026 Prediction Lineage Freeze

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE  
**Execution type:** Read-only database audit  
**Database writes:** None  
**Model retraining:** None  
**Prediction changes:** None

## 1. Frozen prediction run

| Lineage field | Value |
|---|---|
| Prediction run ID | `674dbba9-0931-49ec-8617-7460703f76e7` |
| Model version | `model4_rf_editorial_v1` |
| Model ID | `13` |
| Season | Spring |
| Year | 2026 |
| Prediction rows | 236 |
| Distinct colors | 236 |
| Prediction timestamp | 2026-12-05 06:47:39 UTC |
| Minimum probability | 0.047826 |
| Maximum probability | 0.451514 |
| Average probability | 0.125411 |
| Predicted label = TRUE | 0 |
| Predicted label = FALSE | 236 |

## 2. Grain and completeness checks

The intended prediction grain was checked as:

```text
color_id + season + year
```

Results:

- Duplicate prediction grains: **0**
- NULL probabilities: **0**
- NULL predicted labels: **0**
- NULL color IDs: **0**

The prediction run is internally complete at its stored grain.

## 3. Linkage limitation carried forward

The `model_predictions` table does not contain `feature_id`. Therefore, the preferred exact linkage to the editorial outcome table cannot be performed directly from the prediction table:

```text
model_predictions.feature_id = editorial_ground_truth.feature_id
```

The prediction run can only be connected to editorial outcomes through a controlled fallback using:

```text
color_id + season + year
```

That fallback must be checked for one-to-one uniqueness before metrics are calculated. No fallback linkage was created in this stage.

## 4. Freeze decision

The prediction run is frozen for validation. The following values must not be changed during Chapter 8 validation:

- `run_id`
- `model_version`
- `probability_high_impact`
- `predicted_label`
- `season`
- `year`
- `color_id`

This stage confirms prediction lineage only. It does not establish forecast accuracy.

## 5. Next stage

Proceed to:

```text
Chapter 8 → Part 1 → Stage 2 — Freeze editorial outcome window
```

Stage 2 will document the approved SS2026 editorial article universe and outcome dates. It will remain read-only.
