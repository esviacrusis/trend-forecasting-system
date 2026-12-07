# `platform_color_signal` Staging Process

**Finalized:** 2026-12-01 19:23:00 PST  
**Purpose:** Staged instructions for producing a run-traceable, NBS-aligned social signal layer for engineered features  
**Current state:** `platform_color_signal` is empty; source tables and the 267-color NBS reference are available  
**Database action:** Documentation only; no data changes performed

## 1. Target architecture

```text
social_posts
        + social_post_extractions
        + social_post_metrics
        + color_canonical
        ↓
platform_color_signal
        ↓
engineered_features
```

The approved input period is:

```text
2024-08-01 through 2024-11-30
```

Editorial and retail observations from January 1 through July 31, 2025 remain outcome-validation `Y` and are not part of this signal layer.

## 2. Stage 0 — Confirm scope and controls

### Actions

- Confirm the target experiment: Spring/Summer 2025.
- Confirm the platform input window: August 1–November 30, 2024.
- Confirm platforms: Instagram and Twitter/X.
- Confirm `color_id` is the relational key.
- Confirm `color_canonical` is the NBS authority.
- Confirm a valid registered `run_id` is required.
- Confirm editorial and retail are excluded from same-forecast `X` features.

### Exit criteria

- Date window approved.
- Platform scope approved.
- NBS key policy approved.
- Run-lineage policy approved.

## 3. Stage 1 — Profile sources and references

### Required source tables

```text
social_posts
social_post_extractions
social_post_metrics
platforms
color_canonical
runs
```

### Checks

- Confirm post identity and platform keys.
- Confirm `social_posts.created_at` is available.
- Confirm `social_post_extractions.detected_color_ids` is populated.
- Confirm metrics join by `post_id`.
- Confirm all color IDs exist in `color_canonical`.
- Confirm platform names and IDs are normalized.
- Confirm one intended metrics record or define snapshot aggregation.

### Current evidence baseline

- `social_posts`: 62,242 rows;
- `social_post_extractions`: 19,276 rows;
- `social_post_metrics`: 62,242 rows;
- target-window posts: 23,747;
- target-window posts with color extraction: 9,366;
- target-window exploded color observations: 54,617;
- invalid target-window color IDs: 0;
- `platform_color_signal`: 0 rows.

### Exit criteria

- Source joins are valid.
- Target-window coverage is quantified.
- NBS color-ID validation passes.
- Missing extraction and metric coverage is documented.

## 4. Stage 2 — Build the NBS-aligned daily signal base

### Actions

1. Filter `social_posts.created_at` using:

   ```sql
   created_at >= DATE '2024-08-01'
   AND created_at < DATE '2024-12-01'
   ```

2. Join `social_post_extractions` by `post_id`.
3. Expand `detected_color_ids` into one row per post/color.
4. Validate each `color_id` against `color_canonical`.
5. Aggregate by:

   ```text
   platform_id + color_id + time_bucket_start + run_id
   ```

6. Preserve NBS mapping and source lineage.

### Required base fields

```text
platform_id
color_id
time_bucket_start
time_bucket_end
mention_count
avg_sentiment
run_id
```

### NBS rules

- Use `color_id` as the relational key.
- Join NBS number and hierarchy from `color_canonical`.
- Do not place NBS numbers directly into `color_id`.
- Do not aggregate invalid or unmapped IDs as canonical colors.
- Retain mapping status, confidence, mapping version, and reference version where available.

### Exit criteria

- Daily platform/color rows are created only for the approved window.
- Every populated color ID is valid.
- Every row has a registered run ID.
- No duplicate base grain exists.

## 5. Stage 3 — Add engagement and time-series metrics

### Engagement

Join `social_post_metrics` by `post_id` and calculate a versioned weighted engagement measure. The weights must be documented in run parameters or configuration.

Possible inputs include:

```text
like_count
comment_count
reply_count
repost_count
quote_count
impression_count
save_count
share_count
view_count
bookmark_count
video_play_count
```

### Time-series metrics

Calculate from the daily signal base:

- `velocity_score`;
- `persistence_score`;
- `spike_flag`;
- `lead_lag_index`, only if a governed runway comparison exists.

### Sentiment

Current extraction sentiment is empty. Keep `avg_sentiment` NULL unless a valid sentiment pipeline is added. Do not convert missing sentiment to zero.

### Exit criteria

- Engagement formula is versioned.
- Velocity and persistence rules are documented.
- Missing metrics are distinct from zero metrics.
- Run ID remains attached to every row.

## 6. Stage 4 — Validate and publish `platform_color_signal`

### Required validation

| Check | Required result |
|---|---|
| Date range | Only 2024-08-01 through 2024-11-30 |
| NBS color linkage | All populated IDs valid in `color_canonical` |
| Run lineage | Every row has a registered `run_id` |
| Unique grain | No duplicate `(platform_id, color_id, time_bucket_start, run_id)` |
| Engagement | Populated where source metrics exist |
| Velocity/persistence | Populated or explicitly documented unavailable |
| Sentiment | Valid value or explicit NULL |
| Coverage | Reported by platform and date |
| Missingness | Extraction, metrics, unmapped, and zero activity distinguished |
| Upsert behavior | Uses the existing unique key |

### Publication outputs

```text
platform_color_signal staging CSV or validation report
platform-color run metadata
mapping and coverage summary
unresolved/missingness audit
```

The database table may be populated only after the validation criteria pass.

## 7. Stage 5 — Rebuild and validate engineered features

After Stage 4 passes:

1. Create a new engineered-feature run ID.
2. Use the approved feature window: August 1–November 30, 2024.
3. Run `build_engineered_features.py` with the new UUID.
4. Confirm social fields are populated where signal data exists.
5. Align and confirm Google Trends overlap separately.
6. Compare the new build with the existing 80-row baseline.
7. Preserve the baseline until comparison is accepted.

Editorial and retail remain outside this same-forecast feature build and are used later for SS2025 outcome validation.

## 8. Production-run policy

Automatic run creation is acceptable for manual/development execution. Production should:

- create the run through an orchestrator;
- pass an approved explicit UUID;
- lock code and parameter versions;
- reuse the intended UUID on retries;
- record failures and alert operators;
- prohibit automatic deletion of prior signal or feature runs.

## 9. Final staging decision

The reference tables and NBS mappings are available. The next implementation stage is **Stage 0**, followed by source profiling and a revised NBS/run-aware signal builder. Do not run the current `build_platform_color_signal.py` unchanged because it would create an unscoped, NULL-run, metric-incomplete signal layer.
