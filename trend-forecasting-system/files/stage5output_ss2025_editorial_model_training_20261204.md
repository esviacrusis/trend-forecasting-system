# Stage 5 Output — SS2025 Editorial Model Training

**Stage:** 5 — Editorial-target model training  
**Date:** 2026-12-04  
**Status:** COMPLETE — research-only model artifact created  
**Database writes:** None  
**Feature rebuild:** None  
**Proxy rerun:** None

## Execution

The editorial target was trained against the frozen SS2025 feature run:

```text
feature_run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
target = editorial_label
outcome dataset = files/stage3output_ss2025_editorial_labels_20261204.csv
model version = model4_rf_editorial_v1
```

## Result

| Measure | Result |
|---|---:|
| Training rows | 80 |
| Positive labels | 5 |
| Negative labels | 75 |
| Null labels used | 0 |
| Time-based holdout | Not available; one season only |
| F1 | Not calculated |
| ROC-AUC | Not calculated |

The model artifact was created at:

```text
artifacts/trend_model_editorial_ss2025_20261204.joblib
```

## Interpretation

This is a research-only editorial-outcome model. It is not a production-quality model because the positive class contains only five observations and the dataset contains only one season/year. The artifact should be compared with the existing proxy model, not treated as a validated generalization result.

The retail model was not trained. `retail_adoption_label` still contains positive presence labels only and remains blocked by the one-class safety check.

## Boundary confirmation

- `engineered_features` was read from the frozen run and not modified.
- No database rows were inserted or updated.
- The existing proxy artifact was not changed.
- No combined editorial/retail target was created.
- Editorial and retail targets remain separate.
- No time-based performance metrics are available for this single-season run.

## Traceability

- Label input: `files/stage3output_ss2025_editorial_labels_20261204.csv`
- Readiness validation: `files/stage4output_ss2025_outcome_training_readiness_20261204.md`
- Training code: `train_trend_model.py`
- Model artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`
- Existing baseline: `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`
