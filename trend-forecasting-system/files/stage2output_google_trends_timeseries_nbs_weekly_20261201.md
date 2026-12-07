# Google Trends Stage 2 Output — Normalized NBS Weekly Staging

**Stage:** 2 — Normalize and align Google Trends source package  
**Run date:** 2026-12-01  
**Status:** PASS WITH DOCUMENTED AGGREGATION  
**Feature window:** 2024-08-01 through 2024-11-30  
**Database writes:** None

## 1. Inputs

- CORE: `files/gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE_nbs_aligned.csv`
- EXT: `files/gt_timeseries_ext_womensclothing_2023_2025_weekly_nbs_aligned.csv`

Both files were filtered to the approved feature window before reconciliation.

## 2. Reconciliation results

| Check | Result |
|---|---:|
| CORE source rows in window | 255 |
| EXT source rows in window | 255 |
| Matching CORE/EXT source keys | 255 of 255 |
| CORE-only keys | 0 |
| EXT-only keys | 0 |
| Unique date/canonical-color grains | 221 |
| Grains with multiple rank groups | 17 |
| Canonical colors | 13 |
| Mapping-status failures | 0 |

The CORE and EXT values are not numerically identical because CORE retains the rank-group values while EXT contains the rescaled analytical `interest_index`. This is expected for this package. EXT `interest_index` is therefore used as the authoritative destination value, while the CORE mean is retained as a reconciliation field.

## 3. Normalization rules

1. Keep only source dates from 2024-08-01 through 2024-11-30.
2. Join CORE and EXT on `date`, canonical `color_id`, and `rank_group`.
3. Use the NBS-aligned canonical `color_id` as the relational key.
4. Retain `source_color_id` only as source lineage; it is not used as the database foreign key.
5. Aggregate multiple rank-group observations at the same date/color grain using the arithmetic mean of EXT `interest_index`.
6. Round the aggregated result to the nearest integer because the live `google_trends_timeseries.interest_index` column is integer.
7. Convert `partial_week_flag = N` to `is_partial = false`.
8. Leave `run_id` blank at Stage 2. A controlled ingestion run UUID must be assigned at Stage 3.
9. Preserve NBS hierarchy, category, geography, source file, source run label, and mapping-version metadata for traceability.

## 4. Output profile

Output: `files/stage2output_google_trends_timeseries_nbs_weekly_20261201.csv`

- Output rows: **221**
- Weekly dates represented: **2024-08-04 through 2024-11-24**
- Canonical colors: **13**
- Geography: **United States**
- Category: **Women’s Clothing**
- Time window: **week**
- NBS mapping status: **221 mapped / 0 unresolved**
- Partial-week rows: **0**
- Interest-index range: **0 to 88**
- `use_for_analysis = Y`: **204** rows
- `use_for_analysis = N`: **17** rows; retained for auditability and downstream filtering
- `run_id`: blank for all 221 rows, intentionally pending Stage 3 ingestion control

## 5. Destination readiness

The normalized rows contain the fields needed to prepare `google_trends_timeseries`:

- `keyword`
- canonical `color_id`
- `date`
- integer `interest_index`
- `geography`
- weekly `time_window`
- boolean `is_partial`

Database-managed fields remain pending:

- `run_id`
- `ingested_at`

The output also contains source and NBS lineage columns that should remain in the staging file even though they are not all inserted into the destination table.

## 6. Stage 2 decision

**Proceed to Stage 3.** Stage 3 will assign a controlled ingestion UUID, prepare the destination load shape, and perform the database load only after the run record and load validations are complete.

## 7. Traceability

- Stage 0: `files/stage0output_google_trends_scope_policy_20261201.md`
- Stage 1: `files/stage1output_google_trends_source_profile_20261201.md`
- Staging plan: `docs/GOOGLE_TRENDS_STAGING_PROCESS_FOR_CONFIRMATION_20261201.md`
- Normalization script: `scripts/stage2_normalize_google_trends.py`
