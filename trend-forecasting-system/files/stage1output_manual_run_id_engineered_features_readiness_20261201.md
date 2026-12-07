# Stage 1 Output — Run ID and Feature-Builder Readiness

**Completed:** 2026-12-01 09:23:30 PST  
**Scope:** Read-only live schema and source-readiness validation  
**Database writes:** None

## 1. Stage 1 decision

Stage 1 is complete. The database supports a UUID-linked engineered-feature build, but the current script entry point does not accept a command-line `run_id`. A small code revision is required before Stage 2 can create a run record and execute the UUID-linked build.

## 2. Live schema verification

### `runs`

| Column | Type | Nullable |
|---|---|---|
| `run_id` | uuid | No |
| `started_at` | timestamptz | No |
| `finished_at` | timestamptz | Yes |
| `pipeline_name` | text | No |
| `params_json` | jsonb | No |
| `notes` | text | Yes |

### `engineered_features`

Relevant fields:

| Column | Type | Nullable |
|---|---|---|
| `color_id` | bigint | No |
| `season` | text | Yes |
| `year` | integer | Yes |
| `feature_window_start` | date | Yes |
| `feature_window_end` | date | Yes |
| `run_id` | uuid | Yes |

Verified constraints:

- `engineered_features.run_id` has a foreign key to `runs.run_id`.
- `engineered_features` has a unique key on `(color_id, season, year, feature_window_start, feature_window_end, run_id)`.
- `runs.run_id` is the required UUID primary key.

## 3. Current feature baseline

| Check | Result |
|---|---:|
| Existing `engineered_features` rows | 80 |
| Existing rows with `run_id IS NULL` | 80 |
| Existing distinct feature grains | 80 |
| Existing non-null feature-build run IDs | 0 |
| Existing `runs` rows | 57 |
| Feature-related run records identified by pipeline name | 0 |

The existing 80 rows remain the NULL-run comparison baseline.

## 4. Source readiness

| Source | Rows | Date range / coverage | Result |
|---|---:|---|---|
| Runway-derived contexts | 80 | Feature windows: 2024-10-07 to 2024-11-04 | Ready for current builder |
| `platform_color_signal` | 0 | No dates | Not ready for social features |
| `trends_signal` | 13 | 2023-08-01 to 2023-11-30 | No overlap with current feature windows |
| Editorial ground truth | Not consumed by current builder | Post-forecast `Y` | Excluded by current design |
| Retail validated dataset | Not consumed by current builder | Declared SS2025 outcome window | Excluded by current design |

## 5. Code readiness

The current module contains an internal `main(run_id: Optional[str] = None)` parameter and passes `run_id` into the insert rows. However, its command-line entry point currently calls:

```python
main()
```

There is no current `argparse` or `--run-id` command-line option. Stage 2 must therefore revise the entry point or provide another controlled UUID injection method before execution.

## 6. Stage 1 exit criteria

| Check | Result |
|---|---|
| `runs` schema verified | Pass |
| `engineered_features.run_id` type verified | Pass: UUID |
| Foreign key verified | Pass: `runs.run_id` |
| Unique feature key verified | Pass; includes `run_id` |
| NULL-run baseline counted | Pass: 80 rows |
| Source coverage checked | Pass |
| Script accepts run ID at CLI | **Not yet; Stage 2 code revision required** |
| Database changes performed | No |

## Stage 1 decision

Proceed to **Stage 2 — revise the feature-builder entry point and create the manual run record**. Do not insert a run record until the UUID-passing method is implemented and reviewed.
