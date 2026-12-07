# Google Trends Stage 3 Output — `google_trends_timeseries` Load

**Stage:** 3 — Assign run ID and prepare/load destination rows  
**Run date:** 2026-12-01  
**Status:** COMPLETE — EXISTING LOAD VALIDATED; NO DUPLICATES INSERTED

## 1. Stage 3 objective

Assign controlled run lineage, create the destination load shape, validate unique grains, and publish the normalized Google Trends rows to `google_trends_timeseries`.

## 2. Idempotency decision

The live database already contained the exact Stage 2 target-window dataset under the completed run:

`749168bd-3761-4e72-b9d0-5ca13c2d6051`

The existing rows matched the Stage 2 output on:

- 221 date/color grains;
- date;
- geography;
- weekly time window;
- integer `interest_index`; and
- partial-week status.

The only difference was destination keyword casing: the database stores lowercase keywords, while the Stage 2 lineage file retains canonical display names. Stage 3 normalizes the destination `keyword` to lowercase.

Because the same run was already complete and the values matched, Stage 3 did **not** insert a second copy of the rows. This preserves the unique destination grain and makes the load repeatable.

## 3. Final load file

Output: `files/stage3output_google_trends_timeseries_load_20261201.csv`

The file contains the destination fields:

`keyword`, `color_id`, `date`, `interest_index`, `geography`, `time_window`, `is_partial`, and `run_id`.

## 4. Validation results

| Check | Result |
|---|---:|
| Load-file rows | 221 |
| Assigned run ID | `749168bd-3761-4e72-b9d0-5ca13c2d6051` |
| Date range | 2024-08-04 to 2024-11-24 |
| Canonical colors | 13 |
| Unique destination grains | 221 |
| Duplicate grains | 0 |
| Blank destination fields | 0 |
| Target-window rows already live | 221 |
| New duplicate rows inserted | 0 |

The date range ends on November 24 because the source is weekly and its weekly observation dates fall on Sundays. The source was correctly filtered using the approved inclusive window through November 30.

## 5. Live destination status

`google_trends_timeseries` now contains the validated Google Trends rows for the approved SS2025 feature window. The existing database run remains the authoritative lineage record for this package.

Database-managed `ingested_at` was supplied by the destination default for the existing load.

## 6. Stage 3 decision

**Proceed to Stage 4.** The next stage is to build or refresh `trends_signal` for the 2024-08-01 through 2024-11-30 feature window using the newly validated Google Trends observations, while preserving the existing table’s metric definitions and run lineage.

## 7. Traceability

- Stage 0: `files/stage0output_google_trends_scope_policy_20261201.md`
- Stage 1: `files/stage1output_google_trends_source_profile_20261201.md`
- Stage 2 CSV: `files/stage2output_google_trends_timeseries_nbs_weekly_20261201.csv`
- Stage 2 report: `files/stage2output_google_trends_timeseries_nbs_weekly_20261201.md`
- Stage 3 load file: `files/stage3output_google_trends_timeseries_load_20261201.csv`
- Load preparation script: `scripts/stage3_prepare_google_trends_load.py`
