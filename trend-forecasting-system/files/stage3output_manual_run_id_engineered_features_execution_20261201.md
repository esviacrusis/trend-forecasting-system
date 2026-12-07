# Stage 3 Output — UUID-Linked Engineered Features Execution

**Completed:** 2026-12-01 18:25:47 PST  
**Run ID:** `b865d32c-3b08-475b-be8c-d12a4bb5aa12`  
**Execution:** `build_engineered_features.py --run-id <RUN_UUID>`  
**Database action:** 80 UUID-linked feature rows upserted

## 1. Execution result

The revised feature builder executed successfully:

```text
Found 80 runway color-season contexts
Built 80 engineered feature rows
Upserted 80 rows into engineered_features
```

## 2. UUID linkage validation

| Check | Result |
|---|---:|
| Rows linked to registered UUID | 80 |
| Distinct colors | 80 |
| Distinct feature grains | 80 |
| New rows with NULL `run_id` | 0 |
| Duplicate feature grains within run | 0 |
| Existing NULL-run baseline rows preserved | 80 |
| Run `finished_at` set | No; deferred until Stage 4 validation passes |

## 3. Feature coverage

| Field group | Result |
|---|---:|
| Editorial-null rows | 80 |
| Google Trends-null rows | 80 |
| Social-both-null rows | 80 |
| `adoption_curve = unknown` | 80 |

These values match the earlier baseline because the source coverage and feature calculations were not changed. The UUID now provides execution-level lineage.

## 4. Interpretation

The controlled run successfully proves that the feature-builder can create a separate, traceable feature build without overwriting the previous NULL-run rows.

The resulting rows are still runway-only in practice:

- `platform_color_signal` has no rows;
- `trends_signal` has no records overlapping the feature windows;
- editorial and retail remain outside the current feature-builder by design.

## Stage 3 decision

Proceed to **Stage 4 — validate and compare the UUID-linked run against the NULL-run baseline**. Do not mark the `runs` record finished until the comparison validation is complete.
