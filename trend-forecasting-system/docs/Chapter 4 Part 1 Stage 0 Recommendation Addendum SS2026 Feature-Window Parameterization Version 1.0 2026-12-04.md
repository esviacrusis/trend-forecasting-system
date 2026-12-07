# EXECUTION STRUCTURE — CHAPTER 4 → PART 1 → STAGE 0

## Recommendation Addendum: SS2026 Feature-Window Parameterization

**Version:** 1.0  
**Date:** 2026-12-04  
**Status:** Recommendation implemented in code; feature build not executed  
**Execution position:** Chapter 4 → Part 1 → Stage 0

## 1. Purpose

This document records the finalized recommendation for addressing the SS2025 hardcoded feature window in `build_engineered_features.py` before constructing SS2026 engineered features.

This document records the recommendation and its implementation status. The code change has been applied, but no feature generation, database insertion, or pipeline rerun has been performed.

## 2. Finding confirmed during Stage 0

The current feature builder contains the following fixed dates:

```python
feature_window_start = date(2024, 8, 1)
feature_window_end = date(2024, 11, 30)
```

Those dates are appropriate for the prior SS2025 experiment but are not appropriate for SS2026.

The current implementation also retrieves all runway color-season-year contexts from `shows` and `runway_color_presence`. Therefore, changing only the dates could apply one window to multiple seasons and weaken season-level traceability.

## 3. Final recommendation

Implement controlled, season-aware feature-builder parameters before the SS2026 feature run.

### Required parameters

```text
--season SS2026
--year 2026
--feature-window-start 2025-08-01
--feature-window-end 2025-11-30
```

### Required behavior

1. Pass the season, year, and feature-window values through the feature-builder call chain.
2. Filter the runway context query to the requested season and year.
3. Remove silent date defaults for new runs.
4. Fail validation when season, year, or feature-window values are missing or inconsistent.
5. Confirm that SS2026 resolves to the approved feature window of 2025-08-01 through 2025-11-30.
6. Preserve the existing `run_id` behavior:
   - automatic UUID for a new manual run;
   - explicit registered UUID for a controlled rerun.
7. Record the approved parameters in `runs.params_json` and the execution report.
8. Add a preflight or dry-run mode that reports the expected season, row count, and source coverage before upsert.

## 4. SS2026 parameter validation rules

| Validation item | Required result |
|---|---|
| Season | `SS2026` |
| Year | `2026` |
| Feature-window start | `2025-08-01` |
| Feature-window end | `2025-11-30` |
| Forecast cutoff | `2025-11-30` |
| Editorial evidence | Excluded from same-forecast `engineered_features` |
| Retail evidence | Not available for SS2026; excluded from same-forecast `engineered_features` |
| Instagram evidence | Included only when dated on or before the cutoff |
| Google Trends evidence | Included only when dated on or before the cutoff |
| NBS reference | ISCC-NBS / NBS-SP-440, 267 colors |
| Run ID | Real UUID, automatically created or explicitly supplied |

## 5. Why this recommendation is preferred

Simply replacing the hardcoded SS2025 dates is not sufficient because it would:

- allow the wrong season to be processed;
- apply an SS2026 window to unrelated seasons;
- make reruns less reproducible;
- weaken `run_id` and parameter lineage; and
- make it harder to distinguish a controlled SS2026 forecast from a legacy SS2025 rerun.

Explicit season/year scoping and explicit feature-window parameters preserve reproducibility and prevent accidental cross-season processing.

## 6. Implementation record

The recommendation was implemented in `build_engineered_features.py` with the following behavior:

- explicit required `--season`, `--year`, `--feature-window-start`, and `--feature-window-end` arguments;
- `SS2026` alias resolution to the database season value `Spring` and year `2026`;
- season/year filtering in the runway context query;
- Spring/SS window validation against August–November of the preceding year;
- run metadata recording for season, year, window, cutoff, and row count;
- `--dry-run` preflight mode that does not create a run record or upsert feature rows; and
- preservation of automatic and explicit `run_id` behavior.

Validation completed without database writes:

- Python AST parse passed;
- SS2026 scope validation passed;
- incorrect-window rejection passed; and
- command-line help verified the new required arguments and `--dry-run` option.

## 7. Execution boundary

The following actions remain explicitly deferred:

- running `build_engineered_features.py`;
- inserting or updating `engineered_features`;
- creating a new run record;
- changing database schema; and
- generating SS2026 predictions.

## 8. Future implementation acceptance criteria

Before implementation is accepted, the revised code must demonstrate that it can:

- accept explicit season/year/window parameters;
- restrict the source query to SS2026;
- reject missing or inconsistent parameters;
- record the parameters and `run_id` in run metadata;
- produce a preflight summary without database upsert; and
- preserve controlled SS2025 rerun reproducibility.

## 9. Reference execution naming

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 1 — SS2026 Scope and Leakage Freeze
Stage: Stage 0 — Confirm season, cutoff, feature window, and outcome window
Document type: Recommendation addendum
Status: Code change complete; feature build not executed
Next authorized activity: Chapter 4 → Part 1 → Stage 1, after user confirmation
```

## 10. Traceability

- Primary roadmap: `docs/Execution Structure Chapters 4-7 SS2026 Prediction and Validation Version 1.0 2026-12-04.md`
- Stage 0 output: `files/ch4_part1_stage0_ss2026_scope_freeze_20261204.md`
- Implementation under review: `build_engineered_features.py`

## 11. Version history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | Finalized the recommendation to parameterize feature windows and scope execution by season and year; no implementation executed. |
| 1.1 | 2026-12-04 | Implemented the season-aware feature-builder change and validated it without running the feature pipeline. |
