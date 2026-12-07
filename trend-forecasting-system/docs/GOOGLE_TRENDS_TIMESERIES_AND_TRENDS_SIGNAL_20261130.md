# `google_trends_timeseries` and `trends_signal`

## 1. Purpose

This document defines the roles, structures, NBS alignment rules, and downstream use of:

```text
public.google_trends_timeseries
public.trends_signal
```

The design treats Google Trends as a color-interest amplifier for machine learning. `trends_signal` is an aggregate signal table, not a copy of every source or audit field.

## 2. Pipeline role

```text
Google Trends files
        ↓
google_trends_timeseries
        ↓
trends_signal
        ↓
engineered_features
        ↓
model_predictions
```

The broader feature pipeline combines runway, social, and Google Trends signals before producing `engineered_features`.

## 3. Current destination structures

### `google_trends_timeseries`

Current columns:

```text
gt_id bigint
keyword text
color_id bigint
date date
interest_index integer
geography text
time_window text
is_partial boolean
run_id uuid
ingested_at timestamptz
```

The table is currently empty. Its intended grain is one Google Trends observation for a color, date, geography, and time window.

### `trends_signal`

Current columns:

```text
trends_signal_id uuid
color_id bigint
window_start date
window_end date
runway_prominence real
social_score real
search_score real
diffusion_speed real
time_to_peak_days integer
persistence_metric real
confirmation_flag boolean
run_id uuid
created_at timestamptz
```

The table is currently empty. Its intended grain is:

```text
color_id + window_start + window_end + run_id
```

## 4. NBS alignment

The authoritative relationship is:

```text
color_id → color_canonical.color_id → ISCC-NBS color
```

After the NBS-only reset:

```text
color_id = iscc_nbs_number
```

The production tables do not need duplicate NBS Level 1/2/3 columns for the current ML pipeline. The canonical relationship is sufficient for feature generation and model use. Rich NBS metadata remains in staging for audit purposes.

## 5. Current Google Trends package

The package uses two files:

```text
gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE.csv
gt_timeseries_ext_womensclothing_2023_2025_weekly.csv
```

Both contain 2,295 rows and align on:

```text
date + source_color_id + rank_group + source_run_label
```

The NBS-aligned outputs are:

```text
files/gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE_nbs_aligned.csv
files/gt_timeseries_ext_womensclothing_2023_2025_weekly_nbs_aligned.csv
```

Alignment results:

- 2,295 rows in each output.
- 13 observed NBS colors.
- `color_id = iscc_nbs_number` for every row.
- Legacy IDs preserved as `source_color_id`.
- CORE and EXT rows remain fully joinable.
- Mapping version: `nbs-only-reset-20261130`.
- Reference version: `NBS-SP-440`.

## 6. CORE and EXT responsibilities

The CORE file supplies color names, NBS hierarchy, rank group, raw Google Trends values, category, geography, and source lineage.

The EXT file supplies weekly time grain, adjusted `interest_index`, rescale factor, `use_for_analysis`, season fields, low-data flags, partial-week flags, and outlier flags.

The files must be joined before loading or aggregation. The join is one-to-one across all 2,295 rows.

## 7. Timeseries ingestion mapping

Recommended mapping:

| Source | Destination |
|---|---|
| CORE `color` | `keyword` |
| aligned NBS `color_id` | `color_id` |
| EXT `date` | `date` |
| EXT `interest_index` | `interest_index` |
| CORE `geography` | `geography` |
| EXT `time_grain` | `time_window` |
| EXT `partial_week_flag` | `is_partial` |
| database processing UUID | `run_id` |
| database timestamp | `ingested_at` |

The source run label is not a database UUID. A `runs` record must be created before ingestion.

The source contains High, Mid, and Low rank groups. The raw group detail remains in staging. Since the destination table has no `rank_group` column, the loading policy must be explicit:

- validate and aggregate rank groups before loading; or
- load only rows where `use_for_analysis = Y` and preserve excluded rows in staging.

High, Mid, and Low values must not be averaged blindly because the EXT file applies different rescaling factors.

## 8. Trends signal aggregation

`trends_signal` is built after the timeseries values are validated and NBS-aligned.

Minimum signal mapping:

```text
color_id             ← NBS-aligned color_id
window_start         ← analysis window start
window_end           ← analysis window end
search_score         ← aggregated Google Trends interest
diffusion_speed      ← derived movement metric
time_to_peak_days    ← derived peak-timing metric
persistence_metric   ← derived persistence metric
confirmation_flag    ← validated confirmation rule
run_id               ← trends-signal build run UUID
```

`runway_prominence` and `social_score` may remain null for a Google Trends-only signal. The feature-engineering code obtains runway and platform metrics through their respective source tables.

## 9. Code contract

`build_engineered_features.py` reads `trends_signal` using:

```sql
AVG(search_score)
AVG(diffusion_speed)
AVG(time_to_peak_days)
```

filtered by:

```text
color_id
window_start
window_end
```

Therefore, the compact `trends_signal` structure is sufficient for the current ML pipeline. It does not need to duplicate every NBS, geography, category, or query-lineage field.

## 10. Required controls before ingestion

Before loading `google_trends_timeseries`:

1. Confirm every `color_id` equals the NBS number.
2. Confirm every color ID exists in `color_canonical`.
3. Create a database `runs` record.
4. Decide the rank-group loading policy.
5. Use EXT `interest_index` consistently.
6. Set `is_partial` from `partial_week_flag`.
7. Preserve source files and run labels in staging.

Before loading `trends_signal`:

1. Aggregate only validated timeseries rows.
2. Use one row per color and analysis window.
3. Use NBS-aligned `color_id` values.
4. Populate a real signal-build `run_id`.
5. Confirm no duplicate `color_id + window_start + window_end + run_id` keys.
6. Confirm search metrics are not unintentionally averaged across incompatible rank groups.

## 11. Conclusion

The existing table structures are adequate for the current ML implementation. The required work is ingestion logic:

```text
legacy color_id
→ NBS color_id
→ validated weekly timeseries
→ aggregated trends_signal
→ engineered_features
→ machine learning
```

Additional source metadata should remain in staging unless future model requirements demonstrate that it belongs in the production signal tables.
