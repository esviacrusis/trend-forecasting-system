# Chapter 3 — Part 1 — Stage 1 Output

## SS2025 Retail Adoption Model Training

**Execution Structure:** Chapter 3 — SS2025 Outcome-Based Model Training and Comparative Evaluation  
**Part:** Part 1 — Retail Model Training  
**Stage:** Stage 1 — Train the retail adoption model  
**Date:** 2026-12-04  
**Status:** COMPLETE — research-only artifact created  
**Database writes:** None  
**Feature rebuild:** None

## 1. Execution

The model was trained using:

```text
target = retail_adoption_label
feature_run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
training rows = 80
positive labels = 40
negative labels = 40
```

Model version:

```text
model4_rf_retail_adoption_v1
```

## 2. Artifact

```text
artifacts/trend_model_retail_ss2025_20261204.joblib
```

The artifact records:

- the explicit retail target;
- the frozen feature run context;
- the approved retail policy version;
- the feature columns;
- the single-year validation method; and
- feature importance values.

## 3. Feature importance snapshot

| Feature | Relative importance |
|---|---:|
| `runway_prominence_score` | 0.2216 |
| `twitter_weighted_engagement` | 0.2052 |
| `avg_persistence_score` | 0.1741 |
| `instagram_weighted_engagement` | 0.1583 |
| `avg_velocity_score` | 0.1546 |
| `runway_looks_with_color` | 0.0805 |
| `google_trends_avg_index` | 0.0036 |
| `time_to_peak_days` | 0.0021 |

These are model-specific importance values, not causal effects. Google Trends importance is especially limited by sparse coverage.

## 4. Validation limitation

The training run reports no F1 or ROC-AUC because only one season/year is available and no time-based holdout can be constructed. This is a research-only SS2025 artifact, not a validated production model.

## 5. Interpretation

The model estimates the likelihood that a Vogue/NBS color belongs to the approved retail-adoption presence class. It does not estimate sales, demand intensity, or commercial strength.

## 6. Boundary confirmation

- No database rows were inserted or updated.
- `engineered_features` was not modified.
- The editorial model was not changed.
- The proxy model was not changed.
- No combined target was created.
- No production predictions were generated.

## 7. Next action

Proceed to **Chapter 3 → Part 1 → Stage 2 — Validate the retail model artifact and metrics**.

## 8. Traceability

- Authorization: `files/ch3_part1_stage0_ss2025_retail_training_authorization_20261204.md`
- Target file: `files/ch1_part2_stage1_ss2025_retail_target_validated_20261204.csv`
- Training code: `train_trend_model.py`
- Artifact: `artifacts/trend_model_retail_ss2025_20261204.joblib`
- Policy version: `retail_presence_approved_coverage_v2_20261204`

### Revision notation — 2026-12-04

The retail adoption model was trained successfully after the target was revised to 40 positive and 40 negative labels. The artifact is restricted to research interpretation because the cohort contains one season only.
