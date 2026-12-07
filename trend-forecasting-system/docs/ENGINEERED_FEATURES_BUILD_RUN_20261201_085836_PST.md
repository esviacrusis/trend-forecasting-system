# Engineered Features Build Run Log

**Run date/time:** 2026-12-01 08:58:36 PST  
**Execution module:** `build_engineered_features.py`  
**Database:** configured PostgreSQL production database  
**Operation:** Build and upsert `engineered_features`  
**Database write:** Yes; 80 rows upserted  
**Run ID:** NULL in the current script invocation

## Run-ID constraint verification

The live schema confirms that `engineered_features.run_id` is a nullable UUID with a foreign key to `runs.run_id`. The engineered-feature unique key is:

```text
(color_id, season, year, feature_window_start, feature_window_end, run_id)
```

Because PostgreSQL permits multiple `NULL` values in a unique key, a future rerun with `run_id = NULL` can create additional rows instead of updating the existing feature build. A UUID-linked run must therefore be created in `runs` first; an arbitrary UUID that is not present in `runs` can fail the foreign-key constraint.

## 1. Executive summary

The feature-builder executed successfully and created 80 engineered-feature rows for Spring 2025. The current implementation populated runway-derived fields, but social and Google Trends fields were null because the source signals did not overlap the feature windows. Editorial fields were null by design, and retail is not yet consumed by the current feature-builder.

The output is therefore a **runway-only feature baseline**, not yet a complete Vogue + social + Google Trends feature set.

## 2. Summary results

| Metric | Result | Interpretation |
|---|---:|---|
| Runway color-season contexts found | 80 | Source contexts available to the builder |
| Engineered-feature rows built | 80 | One row per color/season/year/window/run combination |
| Rows upserted | 80 | Database write completed |
| Distinct colors | 80 | 80 distinct `color_id` values |
| Season/year coverage | Spring 2025 | Current official runway context |
| Editorial-null rows | 80 | Editorial features are not implemented in this builder |
| Google Trends-null rows | 80 | No trends row overlapped the feature windows |
| Social-both-null rows | 80 | `platform_color_signal` is empty |
| `adoption_curve = unknown` | 80 | Velocity/persistence inputs were unavailable |

## 3. Detailed output coverage

### 3.1 Engineered-feature table

Post-run database validation returned:

```text
engineered_features rows: 80
distinct colors:          80
distinct season/year:      1
editorial-null rows:      80
trends-null rows:         80
social-both-null rows:    80
```

Season/year distribution:

| Season | Year | Rows |
|---|---:|---:|
| Spring | 2025 | 80 |

Adoption-curve distribution:

| Adoption curve | Rows |
|---|---:|
| `unknown` | 80 |

### 3.2 Feature-window coverage

The generated feature windows were:

```text
minimum feature_window_start: 2024-10-07
maximum feature_window_end:   2024-11-04
```

The runway source showed:

```text
runway_color_presence rows joined to shows: 11,006
minimum show date: 2024-10-07
maximum show date: 2024-10-07
```

The `season = Spring` and `year = 2025` values come from `shows`; the show-date range reflects the current populated runway records.

## 4. Important data-coverage findings

### Social signal coverage

`platform_color_signal` currently contains:

```text
rows: 0
```

Consequences:

- `twitter_weighted_engagement` is null;
- `instagram_weighted_engagement` is null;
- `cross_platform_coverage` is zero;
- `avg_velocity_score` is null;
- `avg_persistence_score` is null;
- `adoption_curve` becomes `unknown`.

### Google Trends coverage

`trends_signal` currently contains:

```text
rows: 13
minimum window start: 2023-08-01
maximum window end:   2023-11-30
```

Those records do not overlap the generated 2024-10-07 through 2024-11-04 feature windows. Consequently, all 80 rows have null Google Trends metrics.

### Editorial coverage

The current `build_engineered_features.py` explicitly assigns:

```text
editorial_mention_count = NULL
editorial_weighted_score = NULL
```

This is consistent with the leakage-control design: post-forecast editorial evidence is treated as outcome `Y`, not as an input feature for the same forecast.

### Retail coverage

The current feature-builder does not query the retail staging output or `retail_product_colors`. The validated retail dataset remains a separate SS2025 outcome-validation source and is not included in these 80 feature rows.

## 5. Comparison baseline for future runs

Use this table when comparing a future feature-builder execution:

| Checkpoint | Current baseline | Desired future interpretation |
|---|---:|---|
| Feature rows | 80 | Increase or change only when official runway context changes |
| Social signal rows | 0 | Should be populated before claiming social features are present |
| Trends signal rows | 13, dated 2023 | Must overlap the feature windows to populate metrics |
| Editorial-null rows | 80 | Expected for same-forecast leakage control |
| Retail included in builder | No | Requires explicit downstream implementation decision |
| Unknown adoption curves | 80 | Should decrease after platform signals are available |
| Run ID | NULL | Future runs should use a controlled ingestion/run UUID |

## 6. Reproducibility and next actions

Execution command:

```bash
python3 build_engineered_features.py
```

The script upserts rows into `engineered_features`. Because the invocation used a null `run_id`, future reruns should use a controlled run record or the script should be revised to require a non-null run UUID for idempotent comparison.

Recommended next checks:

1. Populate or verify `platform_color_signal` for the official feature window.
2. Align `trends_signal` coverage to the runway-derived feature windows.
3. Keep editorial and retail as post-forecast validation data for SS2025.
4. Rerun the builder after source coverage is corrected.
5. Compare the next run to this log before training the model.

## 7. Status

| Area | Status |
|---|---|
| Python execution | Complete |
| Database upsert | Complete |
| Runway-derived features | Populated |
| Social-derived features | Not populated; source table empty |
| Google Trends-derived features | Not populated; no window overlap |
| Editorial outcome integration | Not part of current builder |
| Retail outcome integration | Not part of current builder |
| Complete ML-ready feature set | Not yet complete |
