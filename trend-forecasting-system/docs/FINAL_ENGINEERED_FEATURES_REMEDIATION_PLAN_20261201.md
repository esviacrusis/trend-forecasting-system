# Final Engineered Features Remediation and Build Reference

**Finalized:** 2026-12-01 18:59:44 PST  
**Purpose:** Reference plan for producing a complete, traceable multi-source `engineered_features` build  
**Status:** Platform-signal remediation and engineered-feature handoff completed; Google Trends alignment remains pending

## 1. Current baseline

The current UUID-linked feature build is the comparison baseline:

```text
run_id: b865d32c-3b08-475b-be8c-d12a4bb5aa12
rows: 80
season/year: Spring 2025
feature window: 2024-10-07 through 2024-11-04
```

The baseline is structurally valid and traceable. It is not yet a complete multi-source feature set.

Latest handoff run:

```text
platform signal run: 87a5c879-84f6-4b39-aa0c-3568b94e3f83
engineered feature run: e4ce9e4c-613b-49a3-a670-651a56718de8
feature window: 2024-08-01 through 2024-11-30
feature rows: 80
social-populated rows: 80
Google Trends-populated rows: 0
```

## 2. Verified implementation findings

### `build_engineered_features.py`

The current feature builder correctly derives feature context from:

```text
shows
runway_color_presence
```

It reads platform metrics from `platform_color_signal` and Trends metrics from `trends_signal`. It does not currently consume editorial or retail outcomes, which is correct for SS2025 leakage control.

### `platform_color_signal`

The current table had zero rows at the last validation.

The current `build_platform_color_signal.py`:

- reads `social_posts` and `social_post_extractions`;
- does not currently join `social_post_metrics`;
- inserts `mention_count` and `avg_sentiment`;
- leaves `weighted_engagement`, `velocity_score`, and `persistence_score` NULL;
- inserts `run_id = NULL`.

Therefore, simply rerunning the current platform builder would not produce complete social features.

### `trends_signal`

The table had 13 records dated 2023-08-01 through 2023-11-30. These did not overlap the current Spring 2025 feature windows.

The current feature builder therefore produced NULL Google Trends fields for all 80 baseline rows.

### Editorial and retail

Editorial ground truth and retail adoption are SS2025 post-forecast validation outcomes. They should not be placed into the same SS2025 `engineered_features` inputs unless a separate, pre-cutoff modeling decision explicitly authorizes them.

## 3. Final remediation sequence

### Step 1 — Preserve the baseline

- Keep run `b865d32c-3b08-475b-be8c-d12a4bb5aa12` unchanged.
- Do not delete or overwrite its 80 rows.
- Use it for comparison after source coverage is corrected.

### Step 2 — Rebuild `platform_color_signal`

Revise the platform-signal process to:

- use `social_posts`;
- use `social_post_extractions`;
- use `social_post_metrics` where available;
- map all colors to the canonical `color_id`;
- calculate or populate engagement, velocity, persistence, mentions, and sentiment;
- restrict records to the approved feature window;
- attach a valid platform-signal run ID;
- retain source and observation-date lineage.

Required minimum output fields:

```text
platform_id
color_id
time_bucket_start
time_bucket_end
mention_count
weighted_engagement
velocity_score
persistence_score
avg_sentiment
run_id
```

### Step 3 — Align `trends_signal`

Load or generate Google Trends signals that overlap the runway-derived input window:

```text
2024-10-07 through 2024-11-04
```

Validate:

- same canonical `color_id`;
- correct `window_start` and `window_end`;
- source run lineage;
- NBS hierarchy alignment;
- no post-forecast outcome data in the input window.

The existing 2023 Trends records should not be used for the Spring 2025 feature build.

### Step 4 — Add feature-builder preflight checks

Before inserting rows, `build_engineered_features.py` should check:

- runway context exists;
- `platform_color_signal` is non-empty for the target window;
- `trends_signal` overlaps the target window;
- all source color IDs exist in `color_canonical`;
- feature-grain fields are non-null;
- a valid run ID exists;
- no duplicate feature grain exists within the run.

The builder should report source coverage and missingness before completing the run.

### Step 5 — Build a new UUID-linked feature run

After Steps 2–4:

```text
create a new run record
→ execute the feature builder
→ attach the new run UUID
→ preserve the baseline run
→ compare the two builds
```

The new run should be evaluated for:

- row count;
- color coverage;
- social-feature completeness;
- Trends-feature completeness;
- adoption-curve distribution;
- duplicate feature grains;
- source-run lineage;
- null-rate changes.

### Step 6 — Keep outcomes separate

For SS2025:

```text
Vogue/runway + social + Google Trends → engineered_features (X)
editorial ground truth + retail adoption → outcome validation (Y)
```

Editorial and retail should be joined after prediction for evaluation unless a separately approved supervised-target implementation is created.

### Step 7 — Train and evaluate

Only after the feature coverage is corrected:

- run the current proxy-label model as a baseline;
- preserve the run ID in model metadata;
- evaluate predictions against editorial outcomes;
- evaluate predictions against retail outcomes;
- later implement outcome-based training using governed `Y` labels.

## 4. Acceptance criteria for the corrected feature build

The corrected build is acceptable when:

| Check | Required result |
|---|---|
| Run ID | Valid UUID registered in `runs` |
| Feature rows | Expected runway color-season-year coverage |
| Social signal coverage | Non-empty and window-overlapping |
| Social feature values | Engagement/velocity/persistence populated where source data supports them |
| Trends coverage | Window-overlapping records present |
| Trends feature values | No unexplained all-null result |
| Color alignment | All populated color IDs exist in `color_canonical` |
| Feature grain | No duplicates within the run |
| Editorial fields | Null for same-forecast build unless explicitly authorized |
| Retail fields | Not used as same-forecast inputs for SS2025 |
| Comparison | New run compared with the 80-row baseline |
| Run closeout | `finished_at` set only after validation passes |

## 5. Production caveat

Automatic run creation is suitable for manual or development execution. Production should use a stricter process:

- orchestration creates the run record;
- the approved UUID is passed explicitly to the job;
- run parameters and code version are immutable;
- retries reuse the intended run ID;
- failures are recorded and alerted;
- prior feature builds are not deleted automatically.

## 6. Final decision

The platform signal layer is now corrected, published, and linked to a completed engineered-feature handoff. Do not yet claim a complete ML-ready multi-source feature set because Google Trends does not overlap the approved input window. The next workstream is to align `trends_signal` to 2024-08-01 through 2024-11-30, rebuild engineered features with a new UUID, and then proceed to model training and outcome validation.

## 7. Outcome-label transition update — 2026-12-01

The Google Trends alignment and feature rebuild described above are now complete. The current feature run is:

```text
bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

The current model step is the proxy baseline. It should be preserved for comparison, but it must not be represented as the final Y label.

For the next outcome workstream:

```text
engineered_features (X)
    + editorial_ground_truth (editorial_label)
    + retail adoption summary (retail_adoption_label)
    → controlled training/evaluation dataset
```

Editorial and retail observations remain post-forecast validation data for SS2025 and must not be inserted into the pre-forecast feature vector. Separate editorial and retail labels must be retained before any combined outcome policy is approved.

The detailed specification is maintained in `docs/OUTCOME_LABELS_PROXY_EDITORIAL_RETAIL_SPEC_20261201.md`.

### Revision notation — 2026-12-01 22:00 PST

This remediation reference was updated to replace the prior “Google Trends pending” state with the completed Trends-enabled feature run and to establish the next transition from proxy labels to editorial/retail outcome labels. No deletion or replacement of prior run records is authorized by this notation.
