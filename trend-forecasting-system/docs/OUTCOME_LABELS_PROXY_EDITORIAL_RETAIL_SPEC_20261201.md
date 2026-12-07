# Outcome Labels, Proxy Baseline, and Editorial/Retail Training Specification

**Created:** 2026-12-01  
**Status:** Recommended implementation reference; outcome-based training not yet implemented

## 1. Purpose

This document defines how the current proxy model relates to the planned supervised outcome model. It preserves the proxy as a reproducible baseline while establishing editorial ground truth and retail adoption as post-forecast outcome data.

The document distinguishes:

- **X:** pre-forecast engineered inputs;
- **Y:** post-forecast outcome labels; and
- **baseline:** the current proxy-label model used for comparison.

## 2. Current proxy baseline — AS-IS

The current training path is:

```text
engineered_features
        ↓
composite proxy_score
        ↓
is_high_impact = top 30 percent
        ↓
Random Forest / Logistic Regression benchmark
```

The proxy is implemented in `train_trend_model.py` and uses ranked components of:

| Component | Weight |
|---|---:|
| Runway prominence | 0.20 |
| Runway look count | 0.12 |
| Platform coverage | 0.18 |
| Combined Twitter and Instagram engagement | 0.16 |
| Velocity | 0.14 |
| Persistence | 0.12 |
| Google Trends average index | 0.06 |
| Google Trends acceleration | 0.02 |

For the current engineered-feature run `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`:

- 80 rows were used;
- 24 rows received `is_high_impact = 1`;
- 56 rows received `is_high_impact = 0`;
- Google Trends was populated for 3 rows; and
- no time-based holdout was available because only Spring 2025 is present.

The proxy is an interim ranking mechanism. It is not the authoritative outcome label and must not be described as editorial or retail validation.

## 3. Outcome labels — TO-BE

The planned outcome-side design is:

```text
Vogue/runway + social + Google Trends
        ↓
engineered_features = X

Editorial ground truth + retail adoption
        ↓
outcome labels = Y

X + Y
        ↓
outcome-based training and evaluation
```

### 3.1 Editorial outcome

Source table: `editorial_ground_truth`.

The editorial label must include or be traceable to:

```text
feature_id or color_id + season + year
editorial_label
label_source
label_method
outcome_window_start
outcome_window_end
forecast_cutoff
annotated_at
mapping/reference versions
```

`editorial_label = 1` means the governed evidence rules confirm meaningful post-forecast editorial adoption. `editorial_label = 0` may be assigned only when the outcome window and source coverage are sufficient to support a negative conclusion. “No article found” is not automatically a valid negative label.

### 3.2 Retail outcome

Retail source tables: `retail_products` and `retail_product_colors`.

Retail observations should be normalized and aggregated to:

```text
canonical NBS color_id + season + year + outcome window
```

Required retail lineage includes:

```text
product_id
retailer
observed_at
color_text
canonical color_id
NBS mapping status/confidence
availability status
source run ID
```

Retail adoption is a downstream market-presence signal. It is not inserted into the pre-forecast `engineered_features` row for SS2025.

## 4. Feature-table boundary

`engineered_features` remains the X table. It should contain only information available at or before the forecast cutoff:

- runway prominence and look coverage;
- social engagement and platform signals;
- Google Trends interest and movement signals;
- season/year and feature-window metadata; and
- source run lineage.

Editorial and retail outcomes remain outside `engineered_features`. A training-time view, materialized dataset, or controlled join may combine:

```text
engineered_features
JOIN editorial_ground_truth
JOIN retail outcome summary
```

The join must occur only after the feature window is frozen and must be keyed by the approved color/season/year grain.

## 5. Label-policy decision still pending

The first implementation should retain separate fields:

```text
editorial_label
retail_adoption_label
```

Do not collapse them before measuring coverage and agreement. A future governed field may be defined as:

```text
validated_high_impact_label
```

Possible policies include editorial AND retail, editorial OR retail, or a weighted outcome score. The selected policy must be versioned in `label_method` and recorded in the model artifact. Until approved, the proxy remains the comparison baseline.

## 6. Training modes

| Mode | Input | Target | Status |
|---|---|---|---|
| Proxy baseline | `engineered_features` | Top 30% `proxy_score` | Implemented |
| Editorial outcome | `engineered_features` joined to editorial labels | `editorial_label` | Planned |
| Retail outcome | `engineered_features` joined to retail adoption labels | `retail_adoption_label` | Planned |
| Combined outcome | `engineered_features` joined to governed combined label | `validated_high_impact_label` | Pending policy |

## 7. Leakage-control contract

For SS2025:

```text
Input X window: 2024-08-01 through 2024-11-30
Outcome Y window: 2025-01-01 through 2025-07-31
```

Rules:

1. Do not place January–July 2025 editorial or retail observations into the pre-forecast feature vector.
2. Freeze `engineered_features` before joining outcomes.
3. Require an outcome-window and forecast-cutoff field for every target label.
4. Distinguish missing evidence from confirmed non-adoption.
5. Record feature run ID, outcome run ID, label policy, and mapping versions.

## 8. Migration steps

1. Preserve the proxy model and its artifact as the baseline.
2. Complete editorial ground-truth ingestion and label governance.
3. Complete retail NBS normalization and adoption aggregation.
4. Create a controlled outcome-label join at color/season/year grain.
5. Add an outcome-based training mode to `train_trend_model.py`.
6. Compare proxy labels with editorial and retail labels.
7. Evaluate using time-separated validation and report coverage separately from model performance.

## 9. Traceability

- Architecture: `docs/EDITORIAL_RETAIL_ML_ARCHITECTURE_EXISTING_VS_TOBE_20261130.md`
- Feature remediation: `docs/FINAL_ENGINEERED_FEATURES_REMEDIATION_PLAN_20261201.md`
- Current proxy code: `train_trend_model.py`
- Current feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Current proxy artifact: `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`

### Revision notation — 2026-12-01 22:00 PST

The proxy baseline, editorial outcome, retail outcome, and leakage-control boundaries were formalized. No outcome-based training behavior was changed by this documentation update.
