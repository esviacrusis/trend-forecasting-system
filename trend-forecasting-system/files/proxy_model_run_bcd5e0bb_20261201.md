# Proxy Model Run — Engineered Features `bcd5e0bb`

**Run date:** 2026-12-01  
**Model:** Random Forest proxy baseline  
**Model version:** `model3_rf_proxylabel_v2`  
**Engineered-feature run:** `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

## Result

- Training rows: **80**
- Season/year: **Spring 2025**
- Proxy labels: **24 high-impact / 56 not high-impact**
- Google Trends fields populated: **3 rows**
- Editorial/retail outcome label: **not used**
- Time-based holdout: **not available** because only one year is present
- F1: not calculated
- ROC AUC: not calculated

The model artifact was saved separately at:

`artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`

## Feature importance

| Feature | Importance |
|---|---:|
| `runway_prominence_score` | 0.2587 |
| `avg_persistence_score` | 0.2288 |
| `runway_looks_with_color` | 0.2254 |
| `instagram_weighted_engagement` | 0.1681 |
| `twitter_weighted_engagement` | 0.0907 |
| `avg_velocity_score` | 0.0251 |
| `google_trends_avg_index` | 0.0022 |
| `time_to_peak_days` | 0.0010 |

The low Google Trends importance is expected because only 3 of 80 rows have Trends values. It should not be interpreted as evidence that Google Trends has low predictive value.

## Control applied

The training query was updated to accept `--run-id`, and this execution was restricted to the selected engineered-feature run. Previous feature runs were not mixed into the proxy model.

## Interpretation

This is a valid MVP proxy baseline for comparing the current feature set. It is not the final supervised model because the target is generated from the composite proxy score rather than editorial ground truth and retail adoption.
