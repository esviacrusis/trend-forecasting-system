# Manual Run ID and Engineered Features Technical Instructions

**Document date:** 2026-12-01  
**Purpose:** Define a staged, auditable process for creating a synthetic/manual ingestion run, attaching its UUID to `engineered_features`, and comparing future feature-build executions.  
**Current state:** The original NULL-run baseline is preserved. The platform-signal handoff is complete, and the latest engineered-feature run uses the approved August 1–November 30, 2024 input window.

## Latest execution status — 2026-12-01

The latest automatic feature build completed successfully:

```text
engineered-feature run_id: e4ce9e4c-613b-49a3-a670-651a56718de8
rows: 80
feature window: 2024-08-01 through 2024-11-30
social-populated rows: 80
Google Trends-populated rows: 0
duplicate feature grains: 0
run status: completed
```

The platform-signal run `87a5c879-84f6-4b39-aa0c-3568b94e3f83` was closed after the successful downstream handoff. Google Trends coverage remains the next remediation workstream.

## 1. Objective

Create or accept a valid run record and use its UUID consistently across the engineered-feature build so that each execution can be traced, compared, rerun, and separated from previous executions.

The intended lineage is:

```text
manual run record
        ↓ run_id
build_engineered_features.py
        ↓
engineered_features.run_id
        ↓
model training / validation / reporting
```

The run UUID should identify the feature-build execution. It should not be confused with a source-specific `source_run_id` or with a `show_id`.

## 2. Run identity policy

For a normal manual execution, the feature-builder now generates a UUID and inserts the corresponding `runs` record automatically before inserting feature rows. For a controlled rerun, an existing UUID may be supplied explicitly. In both cases, the UUID must exist in `runs` before feature rows are written.

Recommended run metadata:

```text
run_type: manual_feature_build
source: official_vogue_social_google_trends
season: Spring
year: 2025
description: SS2025 engineered features build
status: started → completed or failed
```

The live implementation stores this information primarily through `pipeline_name`, `params_json`, and `notes`.

### Live schema verification — 2026-12-01

The live schema confirms:

- `runs.run_id` is a required UUID primary key with a default UUID generator;
- `runs.pipeline_name` and `runs.params_json` are required run metadata fields;
- `engineered_features.run_id` is a nullable UUID;
- `engineered_features.run_id` has a foreign key to `runs.run_id`;
- the engineered-feature unique key is `(color_id, season, year, feature_window_start, feature_window_end, run_id)`;
- the current 80 engineered-feature rows all have `run_id IS NULL`.

Therefore, an arbitrary UUID that has not first been inserted into `runs` can fail the foreign-key constraint. A valid run record is required before a UUID-linked feature build.

## 3. Stage 0 — Confirm scope and policy

### Actions

- Confirm the target experiment: SS2025.
- Confirm that the run covers feature construction, not source ingestion.
- Confirm that editorial and retail records remain post-forecast validation `Y` for SS2025.
- Confirm that only pre-forecast runway, social, and Google Trends information belongs in `engineered_features`.
- Decide whether this run is a replacement, comparison, or new version of the existing NULL-run feature rows.

### Required decision

The recommended policy is:

```text
Do not overwrite the NULL-run rows during the first controlled run.
Create a new UUID-linked feature build and compare the results first.
```

### Exit criteria

- Target season/year confirmed.
- Leakage policy confirmed.
- Run purpose documented.
- Treatment of the existing NULL-run rows documented.

## 4. Stage 1 — Inspect schemas and source readiness

### Actions

Inspect:

- `runs` columns, required fields, and status values;
- `engineered_features.run_id` data type and foreign key;
- unique constraint for engineered features;
- current rows where `run_id IS NULL`;
- source coverage for `runway_color_presence`;
- source coverage for `platform_color_signal`;
- source coverage and date overlap for `trends_signal`;
- model feature columns expected by `model_pipeline_common.py`.

### Current known readiness findings

- 80 existing engineered-feature rows were built with `run_id = NULL`.
- `platform_color_signal` had zero rows at the last check.
- `trends_signal` contained 2023 observations that did not overlap the generated feature windows.
- Editorial and retail are not currently consumed by `build_engineered_features.py`.

### Exit criteria

- The UUID can be inserted into `runs`.
- The UUID can be stored in `engineered_features.run_id`.
- The feature-builder source coverage is documented before execution.

## 5. Stage 2 — Create the manual run record

### Actions

1. For a normal manual run, omit `--run-id`; the script generates a UUID and inserts one run record automatically.
2. For a controlled rerun, supply `--run-id <REGISTERED_UUID>`; the script verifies that the run record exists.
3. Record the UUID printed by the execution in the run log.

### Controls

- Do not reuse a UUID for a materially different build.
- Do not use a `show_id`, `source_run_id`, or arbitrary text value as the feature-build `run_id`.
- Do not assume that a generated UUID alone is sufficient; it must exist in `runs` first.
- If an explicit run record cannot be found, stop before writing engineered features.

### Exit criteria

- One valid run record exists, either created automatically or supplied explicitly.
- The run UUID is captured.
- The run is associated with SS2025 and the manual feature-build purpose.

## 6. Stage 3 — Modify and execute the feature builder

### Execution modes

Normal manual execution automatically creates and registers a UUID:

```text
python3 build_engineered_features.py
```

Controlled rerun execution uses an existing registered UUID:

```text
python3 build_engineered_features.py --run-id <RUN_UUID>
```

The implementation must:

- pass the UUID to `build_rows(..., run_id=run_id)`;
- insert the same UUID into every `engineered_features.run_id` value;
- create the `runs` record automatically when no UUID is supplied;
- fail fast when an explicit UUID is invalid or not registered;
- mark the run completed after successful validation;
- preserve the existing source-window logic;
- avoid changing editorial/retail leakage policy.

### Execution outputs to record

- run UUID;
- execution timestamp;
- source context count;
- feature rows built;
- rows inserted or updated;
- exception status, if any.

### Exit criteria

- Feature rows are linked to the new run UUID.
- No new feature rows are written with `run_id = NULL`.
- The run status is changed to `completed` only after validation passes.

## 7. Stage 4 — Validate lineage, coverage, and comparison

### Required checks

```sql
-- Run-linked row count
SELECT run_id, COUNT(*)
FROM engineered_features
WHERE run_id = '<RUN_UUID>'
GROUP BY run_id;

-- Null run IDs in the new build
SELECT COUNT(*)
FROM engineered_features
WHERE run_id = '<RUN_UUID>'
  AND run_id IS NULL;

-- Duplicate feature grain within the run
SELECT color_id, season, year, feature_window_start, feature_window_end, COUNT(*)
FROM engineered_features
WHERE run_id = '<RUN_UUID>'
GROUP BY color_id, season, year, feature_window_start, feature_window_end
HAVING COUNT(*) > 1;
```

Compare the new run against the prior baseline:

- total rows;
- season/year coverage;
- feature-window dates;
- runway feature nulls;
- social feature coverage;
- Google Trends coverage;
- editorial and retail fields;
- adoption-curve distribution;
- source coverage and missingness.

### Exit criteria

- All new rows have the expected UUID.
- No duplicate feature grain exists within the run.
- Missingness is explained and documented.
- The comparison report is saved.

## 8. Stage 5 — Close the run and prepare downstream ML

### Actions

- Update the `runs` record to `completed` only after Stage 4 passes.
- Attach the run UUID to the feature-build report.
- Mark the feature build as a baseline, candidate, or approved run.
- Use the run UUID in model-training metadata and prediction artifacts.
- Keep editorial and retail outcomes separate for SS2025 validation unless a governed target policy is approved.

### Current modeling limitation

The existing `train_trend_model.py` uses a proxy `is_high_impact` label. It does not yet train directly on the finalized editorial/retail outcome labels. A run-linked feature build therefore improves reproducibility but does not by itself convert the current model into outcome-based supervised learning.

## 11. Current handoff status

The engineered-feature staging workflow has completed the runway and social handoff:

```text
runway + social → engineered_features
```

The remaining input gap is:

```text
Google Trends records must overlap 2024-08-01 through 2024-11-30.
```

Until that overlap is available, the feature set should be described as social-enabled but not complete multi-source input.

## 9. Run comparison record

Every feature-build execution should create a record containing:

```text
run_id
run_started_at
run_completed_at
run_status
season
year
feature_row_count
source_row_counts
feature_window_start
feature_window_end
social_coverage
trends_coverage
editorial_policy
retail_policy
null_rate_summary
code_version_or_commit
notes
```

## 10. Recommended order for this project

```text
Stage 0: approve run policy
    ↓
Stage 1: inspect live schema/source readiness
    ↓
Stage 2: automatically create or explicitly identify the run record
    ↓
Stage 3: revise entry point and run feature builder with UUID
    ↓
Stage 4: validate and compare against NULL-run baseline
    ↓
Stage 5: close run and use the feature set for downstream ML work
```

No stage in this document authorizes deletion of the existing NULL-run rows. Any cleanup or replacement decision should be made only after the UUID-linked comparison is complete.

## 11. Production-run caveat

Automatic run creation is appropriate for manual, development, and controlled capstone executions. A production run should use a stricter orchestration policy:

- the scheduler or orchestration service creates the run record before execution;
- the production job receives an explicit approved UUID;
- production credentials and environment are controlled outside the script;
- run parameters and code version are immutable for the execution;
- retries reuse the intended run UUID rather than silently creating a new version;
- failed runs are recorded and alerted rather than silently treated as successful;
- deletion or replacement of prior feature builds requires a separate release decision.

Therefore, automatic UUID creation is the default convenience for manual execution, not the final production-control policy.
