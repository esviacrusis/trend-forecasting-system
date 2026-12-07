# Google Trends Staging Process — Confirmation Draft

**Drafted:** 2026-12-01 21:11:03 PST  
**Purpose:** Obtain confirmation of the staging sequence before implementing Google Trends changes  
**Scope:** Google Trends input for the Spring/Summer 2025 experiment  
**Database action:** None; confirmation draft only

## 1. Target design

Google Trends is an input signal for `engineered_features`:

```text
Google Trends source data
        ↓
google_trends_timeseries
        ↓
trends_signal
        ↓
engineered_features (X)
```

Approved input window:

```text
2024-08-01 through 2024-11-30
```

Editorial and retail observations from January 1 through July 31, 2025 remain validation outcomes `Y`.

## 2. Stage 0 — Confirm scope and policy

### Actions

- Confirm target: Spring/Summer 2025.
- Confirm input window: August 1–November 30, 2024.
- Confirm geography and Google Trends category.
- Confirm weekly or daily source grain.
- Confirm `color_canonical` as the NBS authority.
- Confirm `color_id` as the relational key.
- Confirm a registered `run_id` for ingestion and signal creation.
- Confirm missing Trends data is distinct from a true zero value.

### Exit criteria

- Window approved.
- Geography/category approved.
- NBS mapping policy approved.
- Run-lineage policy approved.

## 3. Stage 1 — Profile the source package

### Actions

Inspect the source file or API export for:

- keyword;
- source color identifier;
- color name;
- date or week start;
- interest index;
- geography;
- category;
- time-window label;
- partial-period flag;
- source run label.

### Current database baseline

- `google_trends_timeseries`: 1,989 rows;
- current date range: 2023-01-01 through 2025-11-30;
- distinct colors: 13;
- `trends_signal`: 13 rows;
- current `trends_signal` window: 2023-08-01 through 2023-11-30;
- rows currently overlapping the approved 2024 input window: 0.

### Exit criteria

- Source columns identified.
- Observation date field distinguished from ingestion timestamp.
- Target-window coverage quantified.
- Source lineage fields identified.

## 4. Stage 2 — Normalize and align colors to NBS

### Actions

1. Preserve the original source color identifier and keyword.
2. Normalize the source color name or identifier.
3. Resolve it through the approved color crosswalk.
4. Populate canonical `color_id`.
5. Validate `color_id` against `color_canonical`.
6. Attach NBS number and hierarchy metadata for audit/reporting.
7. Retain unmapped terms in a review output.

### NBS rules

- Use canonical `color_canonical.color_id` as the relational key.
- Do not insert an unvalidated source ID into `color_id`.
- Do not assume source IDs equal NBS numbers without a crosswalk.
- Preserve mapping status, confidence, mapping version, and reference version.

### Exit criteria

- Every accepted source color has a valid canonical `color_id`.
- Unmapped terms are quantified.
- NBS mapping lineage is preserved.

## 5. Stage 3 — Stage and load `google_trends_timeseries`

### Actions

- Filter observations to:

  ```sql
  date >= DATE '2024-08-01'
  AND date < DATE '2024-12-01'
  ```

- Preserve the live field name `date`.
- Load the aligned canonical `color_id`.
- Preserve keyword, geography, category/time-window metadata, and partial flags.
- Attach a valid ingestion `run_id`.
- Validate no duplicate source grain exists.

### Required database fields

```text
keyword
color_id
date
interest_index
geography
time_window
is_partial
run_id
```

### Exit criteria

- Target-window records are loaded.
- Canonical color IDs are valid.
- Source lineage is present.
- No duplicate timeseries keys exist.

## 6. Stage 4 — Build `trends_signal`

### Actions

Aggregate the aligned timeseries into signal rows keyed by:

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

`search_score`, `diffusion_speed`, and `time_to_peak_days` must align with the fields read by `build_engineered_features.py`.

### Exit criteria

- Signal rows overlap August 1–November 30, 2024.
- Search scores are populated for accepted colors.
- Derived metrics use documented formulas.
- Duplicate `trends_signal` grains are absent.
- Every signal row has a valid run ID.

## 7. Stage 5 — Validate and hand off to `engineered_features`

### Validation checks

| Check | Required result |
|---|---|
| Input-window coverage | Rows exist for 2024-08-01 through 2024-11-30 |
| NBS alignment | All IDs valid in `color_canonical` |
| Signal dates | Overlap the engineered-feature window |
| Signal metrics | Search score and derived metrics populated or explicitly unavailable |
| Run lineage | Valid registered UUID |
| Duplicate keys | None |
| Missingness | Missing data distinct from zero interest |
| Leakage | No January–July 2025 outcome data in input signals |

### Handoff actions

1. Create a new engineered-feature run ID.
2. Run `build_engineered_features.py` using the approved window.
3. Confirm Google Trends fields are populated.
4. Compare the new build with the social-enabled feature run:

   ```text
   e4ce9e4c-613b-49a3-a670-651a56718de8
   ```

5. Preserve both runs for comparison.

## 8. Outputs by stage

```text
stage0output_google_trends_scope_policy
stage1output_google_trends_source_profile
stage2output_google_trends_nbs_aligned
stage3output_google_trends_timeseries_loaded
stage4output_trends_signal_built
stage5output_google_trends_engineered_features_handoff
```

## 9. Confirmation points

Please confirm these assumptions before implementation:

- Google Trends input window is August 1–November 30, 2024.
- Retail and editorial remain Y-side validation data for January 1–July 31, 2025.
- `color_canonical.color_id` is the relational color key.
- Source IDs are retained separately from canonical IDs.
- Google Trends geography and category are fixed for the experiment.
- Weekly or daily source grain is accepted for signal aggregation.
- A new engineered-feature run is created after Trends alignment; the existing social-enabled run is preserved.
