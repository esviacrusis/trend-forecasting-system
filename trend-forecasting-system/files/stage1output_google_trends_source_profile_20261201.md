# Google Trends Stage 1 Output — Source Profile

**Stage:** 1 — Profile Google Trends source package  
**Run date:** 2026-12-01  
**Status:** PASS WITH SOURCE-SELECTION DECISION  
**Scope:** SS2025 feature inputs for the approved window **2024-08-01 through 2024-11-30**

## 1. Stage 1 objective

Profile the available Google Trends files before normalization or database loading. The profile verifies:

- coverage of the approved feature window;
- source grain and destination-table compatibility;
- color-key availability and NBS alignment;
- geography/category metadata;
- missing values, lineage, and run-control fields; and
- whether the source can proceed to Stage 2.

This stage is read-only. No database rows were inserted or updated.

## 2. Files reviewed

| File | Rows | Date range | Target-window rows | Assessment |
|---|---:|---|---:|---|
| `google_trends_timeseries_mapped_ss2024.csv` | 1,830 | 2023-08-01 to 2023-11-30 | 0 | Not suitable for the SS2025 run; it is a 2023 Fall extract. |
| `trends_signal_ss2024_mapped_preview.csv` | 13 | 2023-08-01 to 2023-11-30 | 0 | Preview only; no `run_id`, and it is outside the approved window. |
| `gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE.csv` | 2,295 | 2023-01-01 to 2025-11-30 | 255 | Suitable raw core candidate for Stage 2. |
| `gt_timeseries_ext_womensclothing_2023_2025_weekly.csv` | 2,295 | 2023-01-01 to 2025-11-30 | 255 | Suitable extended metadata candidate for Stage 2. |
| `gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE_nbs_aligned.csv` | 2,295 | 2023-01-01 to 2025-11-30 | 255 | Preferred NBS-aligned core candidate. |
| `gt_timeseries_ext_womensclothing_2023_2025_weekly_nbs_aligned.csv` | 2,295 | 2023-01-01 to 2025-11-30 | 255 | Preferred NBS-aligned extended candidate. |

The profile inspected both the repository copies and the corresponding source-package files in Downloads where available. File-level counts and coverage were consistent for the candidate 2023–2025 package.

## 3. Preferred source package

Use the NBS-aligned 2023–2025 weekly package for the next stage:

1. `gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE_nbs_aligned.csv`
2. `gt_timeseries_ext_womensclothing_2023_2025_weekly_nbs_aligned.csv`

The CORE file supplies the weekly `interest_index` observation. The EXT file supplies complementary processing metadata such as `time_grain`, `rescale_factor`, `use_for_analysis`, quality flags, season, and season year. Stage 2 should retain only rows dated from **2024-08-01 through 2024-11-30** for this SS2025 feature build.

## 4. Source structure findings

### Core file

The NBS-aligned CORE file contains:

`date`, `color`, `color_id`, `canonical_name`, `iscc_nbs_number`, `iscc_nbs_level1`, `iscc_nbs_level2`, `iscc_nbs_level3`, `rank_group`, `google_trends_value`, `category`, `geography`, `source_file`, `source_run_label`, `mapping_status`, `source_color_id`, `canonical_color_id`, `nbs_mapping_version`, and `nbs_reference_version`.

### Extended file

The NBS-aligned EXT file contains:

`date`, `color_id`, `rank_group`, `source_run_label`, `time_grain`, `interest_index`, `rescale_factor`, `use_for_analysis`, `season`, `season_year`, `low_data_flag`, `partial_week_flag`, `outlier_flag`, `source_color_id`, `color`, `canonical_name`, `iscc_nbs_number`, `iscc_nbs_level1`, `iscc_nbs_level2`, `iscc_nbs_level3`, `category`, `geography`, `source_file`, `mapping_status`, `nbs_mapping_version`, and `nbs_reference_version`.

The live destination table `google_trends_timeseries` also requires a database `run_id` and stores the destination observation as `interest_index`. The source files do not contain a populated `run_id`; Stage 3 must assign one controlled ingestion UUID rather than leaving it blank.

## 5. Coverage and alignment findings

- The preferred package contains **2,295 weekly rows** across **13 colors**.
- It contains **255 rows** in the approved 2024-08-01 through 2024-11-30 window.
- The package uses **United States** as geography and **Women’s Clothing** as category.
- The package is weekly, with dates representing the weekly observation date.
- The preferred aligned files contain valid canonical `color_id` values and NBS fields for all rows inspected.
- The NBS-aligned files retain `source_color_id` separately from canonical `color_id`, which preserves source lineage while keeping the database foreign key stable.
- The source package has no populated `run_id`; this is expected to be supplied during controlled ingestion.
- The extended file has 555 blank `season` and `season_year` values outside the main seasonal labeling pattern. These fields are not required by the current `google_trends_timeseries` schema and should not block the target-window load. They should be retained as source metadata if the staging file carries them.
- The older SS2024 files have no rows in the approved target window and must not be used for the current SS2025 build.

## 6. Destination compatibility decision

The preferred package is compatible with `google_trends_timeseries` after Stage 2 normalization:

| Destination field | Stage 2 source mapping |
|---|---|
| `keyword` | normalized source `color` / `canonical_name` |
| `color_id` | canonical NBS-aligned `color_id`; do not use `source_color_id` |
| `date` | source `date` |
| `interest_index` | EXT `interest_index`, with CORE value used for reconciliation |
| `geography` | source `geography` = `United States` |
| `time_window` | weekly grain, represented as `week` or the project’s approved weekly label |
| `is_partial` | source `partial_week_flag` converted to boolean |
| `run_id` | generated/assigned controlled ingestion UUID |
| `ingested_at` | assigned at database ingestion time |

The CORE and EXT files must be reconciled on the natural source grain before loading. A mismatch in `interest_index`, date, rank group, or canonical color ID must be reported rather than silently overwritten.

## 7. Issues to resolve in Stage 2

1. Confirm the exact weekly date convention and retain it consistently.
2. Reconcile CORE `google_trends_value` with EXT `interest_index`.
3. Restrict the load candidate to 2024-08-01 through 2024-11-30.
4. Preserve `source_color_id` as lineage only; use canonical `color_id` for relationships.
5. Convert the quality flags to the destination representation, especially `partial_week_flag` to `is_partial`.
6. Assign one controlled `run_id` for the Google Trends ingestion package.
7. Preserve category and geography as source metadata; the current feature build expects the approved values.

## 8. Stage 1 decision

**Proceed to Stage 2.** Use the NBS-aligned 2023–2025 weekly CORE and EXT files, filtered to the approved SS2025 feature window. Do not use the older 2023 Fall SS2024 files for this run.

## 9. Traceability

- Stage 0 scope/policy: `files/stage0output_google_trends_scope_policy_20261201.md`
- Google Trends implementation changes: `docs/GOOGLE_TRENDS_FEATURE_WINDOW_ALIGNMENT_AND_CHANGES_20261201.md`
- Staging plan: `docs/GOOGLE_TRENDS_STAGING_PROCESS_FOR_CONFIRMATION_20261201.md`
- Live destination schema reference: `docs/GOOGLE_TRENDS_TIMESERIES_AND_TRENDS_SIGNAL_20261130.md`
- Next stage: Stage 2 — normalize the preferred package and reconcile CORE/EXT observations.
