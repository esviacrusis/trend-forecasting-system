# Chapter 5 → Part 1 → Stage 1 — SS2026 editorial schema compatibility

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **PASS WITH COMPATIBILITY FINDINGS**  
Execution type: read-only model/artifact and database schema audit

- Selected artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`
- Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`
- Artifact feature count: **14**
- Expected feature count: **14**
- Artifact schema exact match: **True**

## Feature compatibility

| Model feature | Source in SS2026 run | Coverage |
|---|---|---:|
| `runway_looks_with_color` | `engineered_features.runway_looks_with_color` | 236/236 |
| `runway_prominence_score` | `engineered_features.runway_prominence_score` | 236/236 |
| `editorial_mention_count` | `engineered_features.editorial_mention_count` | 0/236 |
| `editorial_weighted_score` | `engineered_features.editorial_weighted_score` | 0/236 |
| `twitter_weighted_engagement` | `engineered_features.twitter_weighted_engagement` | 236/236 |
| `instagram_weighted_engagement` | `engineered_features.instagram_weighted_engagement` | 234/236 |
| `cross_platform_coverage` | `engineered_features.cross_platform_coverage` | 236/236 |
| `avg_velocity_score` | `engineered_features.avg_velocity_score` | 236/236 |
| `avg_persistence_score` | `engineered_features.avg_persistence_score` | 236/236 |
| `google_trends_avg_index` | `engineered_features.google_trends_avg_index` | 12/236 |
| `google_trends_acceleration` | `engineered_features.google_trends_acceleration` | 12/236 |
| `time_to_peak_days` | `engineered_features.time_to_peak_days` | 12/236 |
| `sentiment_mean` | `features_json.avg_sentiment` | 236/236 |
| `search_peak` | `features_json.google_trends_peak_index` | 0/236 |

## JSON keys observed

`active_days`, `avg_sentiment`, `first_seen`, `first_show_date`, `last_seen`, `last_show_date`, `total_mentions`

## Findings and decision

- Compatibility finding: At least one direct database feature has incomplete non-NULL coverage.
- Compatibility finding: search_peak is derived from features_json.google_trends_peak_index; the key is present for 0/236 rows and will otherwise be zero-filled by prepare_features().
- The editorial artifact and SS2026 feature run are structurally compatible for the existing preparation pipeline.
- The missing `google_trends_peak_index` key means `search_peak` will be zero-filled for this run; this is a documented coverage limitation and should be retained in the scoring report.

## Next action

Proceed to Chapter 5 → Part 1 → Stage 2 to freeze prediction lineage and define the editorial scoring run metadata.
