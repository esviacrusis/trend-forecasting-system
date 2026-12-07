# Google Trends Feature-Window Alignment and Required Changes

**Documented:** 2026-12-01 21:11:03 PST  
**Purpose:** Define the technical changes required for Google Trends to populate the approved SS2025 engineered-feature window  
**Status:** Reference documentation; no Google Trends changes performed by this document

## 1. Approved experiment window

The Spring/Summer 2025 input feature window is:

```text
2024-08-01 through 2024-11-30
```

Use the half-open source filter:

```sql
date >= DATE '2024-08-01'
AND date < DATE '2024-12-01'
```

Editorial and retail observations from January 1 through July 31, 2025 remain post-forecast validation `Y` and must not enter this Google Trends input window.

## 2. Current live implementation

### `google_trends_timeseries`

| Field | Live type | Role |
|---|---|---|
| `gt_id` | bigint | Source row identifier |
| `keyword` | text | Google Trends query term |
| `color_id` | bigint | Color linkage |
| `date` | date | Observation date; this is the live field name |
| `interest_index` | integer | Search interest value |
| `geography` | text | Geography scope |
| `time_window` | text | Source query/window label |
| `is_partial` | boolean | Partial-period indicator |
| `run_id` | uuid | Ingestion run lineage |
| `ingested_at` | timestamptz | Ingestion timestamp |

Current live coverage:

- rows: **1,989**;
- date range: **2023-01-01 through 2025-11-30**;
- rows with color IDs: **1,989**;
- distinct colors: **13**.

### `trends_signal`

| Field | Live type | Role |
|---|---|---|
| `trends_signal_id` | uuid | Signal row identifier |
| `color_id` | bigint | Canonical color linkage |
| `window_start` | date | Analysis-window start |
| `window_end` | date | Analysis-window end |
| `runway_prominence` | real | Runway context metric |
| `social_score` | real | Social context metric |
| `search_score` | real | Google Trends signal used by feature builder |
| `diffusion_speed` | real | Trend movement metric |
| `time_to_peak_days` | integer | Peak timing metric |
| `persistence_metric` | real | Trend persistence metric |
| `confirmation_flag` | boolean | Confirmation indicator |
| `run_id` | uuid | Signal build lineage |
| `created_at` | timestamptz | Signal creation timestamp |

Current live coverage:

- rows: **13**;
- window range: **2023-08-01 through 2023-11-30**;
- rows within the approved 2024-08-01 through 2024-11-30 window: **0**;
- target-window colors: **0**.

This is why the latest engineered-feature run has Google Trends fields NULL for all 80 rows.

## 3. NBS and color-key alignment

The canonical relationship must be:

```text
Google Trends source color identifier
        ↓ controlled crosswalk
color_canonical.color_id
        ↓
ISCC-NBS number and hierarchy
```

Rules:

- Use canonical `color_canonical.color_id` in both Trends tables.
- Do not insert a raw source color ID directly into the relational `color_id` field.
- Do not assume an NBS number and database `color_id` are interchangeable without a canonical lookup.
- Preserve the original source color identifier in the staging file or source lineage fields.
- Validate every loaded `color_id` against `color_canonical`.
- Retain NBS mapping/reference versions in staging or run parameters.

The current `trends_signal` table is compact and can remain structurally sufficient for the current feature builder. The main required change is correct date-window coverage and validated canonical color linkage, not automatically adding every source metadata field to `trends_signal`.

## 4. Required changes

### Change 1 — Load the correct observation period

Prepare Google Trends weekly or daily observations that cover:

```text
2024-08-01 through 2024-11-30
```

The source file must retain:

```text
keyword
source_color_id
date
interest_index
geography
time_window
is_partial
source_run_id
```

### Change 2 — Apply the canonical NBS crosswalk

Before loading `google_trends_timeseries`:

1. Normalize the source color identifier.
2. Resolve it through the approved NBS/color crosswalk.
3. Populate canonical `color_id`.
4. Validate the ID against `color_canonical`.
5. Preserve unmapped terms in an audit output rather than forcing a mapping.

### Change 3 — Build `trends_signal` for the same window

Aggregate the aligned timeseries into one or more rows per:

```text
color_id + window_start + window_end + run_id
```

Populate:

```text
search_score
diffusion_speed
time_to_peak_days
persistence_metric
confirmation_flag
run_id
```

`search_score` is the field consumed as `google_trends_avg_index` by `build_engineered_features.py`. `diffusion_speed` is consumed as `google_trends_acceleration`. `time_to_peak_days` is consumed directly.

### Change 4 — Add run lineage

Every Trends load and signal build should use a valid registered UUID in `runs`.

Run metadata should identify:

```text
source file or API batch
input date window
geography
query/category configuration
NBS reference version
mapping version
aggregation version
```

### Change 5 — Validate feature-window overlap

Before rebuilding engineered features, verify:

```sql
window_start >= DATE '2024-08-01'
AND window_end <= DATE '2024-11-30'
```

Also verify that the signal rows overlap the feature-builder query conditions:

```sql
window_start >= feature_window_start
AND window_end <= feature_window_end
```

## 5. Feature-builder interaction

The current feature builder reads `trends_signal` using:

```sql
AVG(search_score)
AVG(diffusion_speed)
AVG(time_to_peak_days)
```

for each canonical `color_id` and feature window.

After aligned Trends data is loaded, create a new engineered-feature run. Do not overwrite the existing social-enabled run:

```text
Existing social-enabled run:
e4ce9e4c-613b-49a3-a670-651a56718de8

Next Trends-enabled feature run:
create a new UUID
```

The new run should have:

- feature window: 2024-08-01 through 2024-11-30;
- social fields populated;
- Google Trends fields populated where aligned data exists;
- editorial and retail fields excluded from same-forecast inputs;
- no duplicate feature grains.

## 6. Validation and acceptance criteria

| Check | Required result |
|---|---|
| Timeseries target dates | 2024-08-01 through 2024-11-30 available |
| Canonical color linkage | All loaded IDs exist in `color_canonical` |
| NBS mapping | Mapping/reference versions retained |
| Signal coverage | `trends_signal` has rows in the feature window |
| Signal key | No duplicate `color_id + window_start + window_end + run_id` |
| Search score | Populated for aligned colors |
| Diffusion speed | Populated or explicitly unavailable |
| Time to peak | Populated or explicitly unavailable |
| Run lineage | Valid registered `run_id` |
| Feature output | Google Trends fields no longer all NULL |
| Leakage control | No January–July 2025 editorial/retail data in X |

## 7. Current limitations and concerns

- Existing Trends data covers only 13 colors.
- Existing `trends_signal` has no rows in the approved feature window.
- The live timeseries field is `date`, not `observation_date`; staging documentation must use the live name.
- A source row’s ingestion date must not be confused with its observation date.
- Google Trends values are relative search-interest measures and require consistent geography, category, and query configuration.
- Missing Google Trends data should remain distinguishable from a true zero search signal.
- A Trends-enabled feature run should be compared with the current social-enabled run rather than replacing it.

## 8. Final implementation sequence

```text
profile new Google Trends source package
    ↓
filter August 1–November 30, 2024
    ↓
map source colors to canonical color_id/NBS
    ↓
load google_trends_timeseries with run lineage
    ↓
build trends_signal for the approved window
    ↓
validate dates, colors, metrics, and unique keys
    ↓
rebuild engineered_features with a new UUID
    ↓
compare against the social-enabled feature run
```

## 9. Final decision

The current Google Trends tables are structurally usable, but the data is not aligned to the approved SS2025 feature window. The next work is to load NBS-aligned Google Trends observations for August 1–November 30, 2024, build `trends_signal`, validate it, and generate a new engineered-feature run.
