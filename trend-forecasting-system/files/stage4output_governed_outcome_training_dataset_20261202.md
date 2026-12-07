# Stage 4 Governed Outcome-Training Dataset

**Execution date:** 2026-12-02  
**Status:** Complete; governed training handoff prepared  
**Label policy:** `positive_only_for_validation_v1_20261202`

## Purpose

Create the controlled Y-side handoff from the frozen 80-row outcome-validation dataset. Editorial and retail outcomes remain separate targets. Only rows with approved positive evidence are included in this training handoff; rows with no outcome remain excluded rather than being assigned `0`.

## Result

| Measure | Rows |
|---|---:|
| Frozen feature rows reviewed | 80 |
| Governed rows with at least one approved outcome | 41 |
| Editorial target-eligible rows | 5 |
| Retail target-eligible rows | 40 |
| Rows eligible for both targets | 4 |
| Rows excluded for missing outcomes | 39 |
| Negative labels created | 0 |

## Target fields

The output preserves separate target fields:

```text
editorial_label
retail_adoption_label
```

The model-training code must select one target explicitly. It must not treat the two columns as a combined target and must not use outcome columns as predictors.

## Training eligibility

- Editorial-only training may use the 5 rows where `editorial_training_eligible = 1`.
- Retail-only training may use the 40 rows where `retail_training_eligible = 1`.
- Four rows are eligible for both separate target views.
- The 39 rows with neither outcome are excluded from supervised training but remain represented in the Stage 3 coverage dataset.

## Limitations

- All approved labels are positive; no negative labels are available.
- Editorial training has only 5 labeled rows and is not sufficient for a reliable production model.
- Retail training has 40 provisional presence labels and no approved negatives.
- Retail product counts and adoption scores remain incomplete.
- This handoff supports controlled research evaluation, not a final production target.

## Boundary confirmation

- `engineered_features` was not modified.
- No database writes were performed.
- No combined `validated_high_impact_label` was created.
- The proxy baseline remains unchanged.

Next stage: Stage 5 — choose the first supervised target.
