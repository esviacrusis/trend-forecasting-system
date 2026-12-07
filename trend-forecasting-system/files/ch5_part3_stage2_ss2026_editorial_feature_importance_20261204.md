# Chapter 5 → Part 3 → Stage 2 — SS2026 editorial feature-importance explanation

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **PASS**  
Execution type: read-only artifact explanation

## Model context

- Artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`
- Artifact version: `model4_rf_editorial_v1`
- Target: `editorial_label`
- Feature run scored: `83204b96-7128-4dc4-9c58-89a923f6488e`
- Importance source: Random Forest artifact feature importances

## Ranked feature importance

| Rank | Feature | Relative importance | Share of reported importance |
|---:|---|---:|---:|
| 1 | `avg_velocity_score` | 0.207793 | 20.8% |
| 2 | `instagram_weighted_engagement` | 0.173065 | 17.3% |
| 3 | `runway_prominence_score` | 0.156074 | 15.6% |
| 4 | `twitter_weighted_engagement` | 0.153589 | 15.4% |
| 5 | `avg_persistence_score` | 0.136336 | 13.6% |
| 6 | `runway_looks_with_color` | 0.068634 | 6.9% |
| 7 | `time_to_peak_days` | 0.052580 | 5.3% |
| 8 | `google_trends_avg_index` | 0.051929 | 5.2% |
| 9 | `editorial_mention_count` | 0.000000 | 0.0% |
| 10 | `editorial_weighted_score` | 0.000000 | 0.0% |
| 11 | `cross_platform_coverage` | 0.000000 | 0.0% |
| 12 | `google_trends_acceleration` | 0.000000 | 0.0% |
| 13 | `search_peak` | 0.000000 | 0.0% |
| 14 | `sentiment_mean` | 0.000000 | 0.0% |

## Interpretation

These values describe how the fitted Random Forest divided feature-split importance during training. They are not causal effects, coefficients, or guarantees that increasing a feature will increase editorial probability.

The importance values come from the SS2025-trained artifact and explain model behavior when scoring SS2026. They do not measure SS2026 ground-truth relevance until Chapter 6 validation is performed.

## Coverage caveats

- Google Trends is populated for only 12 of 236 SS2026 feature rows, so its importance should be interpreted cautiously.
- Editorial feature fields are NULL by design because editorial evidence is the outcome target, not an input.
- `search_peak` is zero-filled because `google_trends_peak_index` is absent from the SS2026 `features_json` payload.
- The model was trained on one season and has no time-based holdout metrics.

## Decision

Feature importance is documented as a descriptive explanation appendix. It does not change predictions, labels, model thresholds, or feature rows.

## Next action

Proceed to Chapter 5 → Part 3 → Stage 3 to release the SS2026 forecast as provisional pending Chapter 6 editorial validation.
