# `platform_color_signal` Recommended Changes

**Documented:** 2026-12-01 19:19:53 PST  
**Purpose:** Define the recommended changes and validation controls before building `platform_color_signal` for the approved August 1–November 30, 2024 feature window.  
**Database action:** None; recommendation only

## 1. Executive recommendation

Revise `build_platform_color_signal.py` before populating `platform_color_signal`.

The source data is available and the NBS canonical reference is available. The primary work is to make the signal builder time-valid, run-traceable, metric-complete, and safe to rerun.

The recommended flow is:

```text
social_posts
    + social_post_extractions
    + social_post_metrics
    + color_canonical
    ↓
platform_color_signal
    ↓
build_engineered_features.py
```

## 2. Current verified evidence

| Component | Current result | Interpretation |
|---|---:|---|
| `platform_color_signal` | 0 rows | Signal layer has not been built |
| `social_posts` | 62,242 rows | Source posts are available |
| `social_post_extractions` | 19,276 rows | Color extraction rows are available |
| `social_post_metrics` | 62,242 rows | Engagement metrics are available |
| `color_canonical` | 267 rows | Complete NBS canonical reference is available |
| Social posts in Aug–Nov 2024 | 23,747 | Approved input-window source coverage |
| Extracted posts in Aug–Nov 2024 | 9,366 | Color-bearing posts available for aggregation |
| Exploded color observations in target window | 54,617 | Daily platform/color aggregation input |
| Invalid color IDs in target-window extraction | 0 | Current color-ID linkage is valid |
| Populated extraction sentiment scores | 0 | Sentiment cannot currently be populated from this field |

## 3. Reference-table availability

### 3.1 Social source tables

The required social source tables are available:

- `social_posts` — post identity, platform, creation timestamp, content, and ingestion lineage;
- `social_post_extractions` — detected color IDs, NBS arrays, mapping statuses, confidence, and extraction metadata;
- `social_post_metrics` — likes, comments, replies, reposts, quotes, impressions, saves, shares, views, bookmarks, and video plays;
- `platforms` — platform identity used by `platform_id`.

### 3.2 Canonical color reference

`color_canonical` is available with all 267 NBS rows. It provides:

```text
color_id
canonical_name
iscc_nbs_number
iscc_nbs_level1
iscc_nbs_level2
iscc_nbs_level3
nbs_mapping_status
nbs_mapping_version
nbs_reference_version
```

The platform signal should use `color_id` as its relational key and retain NBS fields through the canonical reference. NBS numbers must not be inserted directly into `platform_color_signal.color_id`.

## 4. NBS alignment requirements

The current extraction data is sufficiently aligned to begin, but the builder should enforce the following:

1. Expand `social_post_extractions.detected_color_ids` into one row per `post_id + color_id`.
2. Validate every `color_id` against `color_canonical.color_id`.
3. Join to `color_canonical` to obtain the authoritative NBS number and hierarchy.
4. Preserve the extraction mapping status and confidence.
5. Preserve the extraction NBS mapping/reference versions.
6. Do not use raw color text or an NBS number as the relational key.
7. Do not silently aggregate unmapped or invalid color IDs.

Recommended output lineage fields for `platform_color_signal` or its staging layer:

```text
run_id
source_run_id
color_id
iscc_nbs_number
iscc_nbs_level1
iscc_nbs_level2
iscc_nbs_level3
nbs_mapping_status
nbs_mapping_confidence
nbs_mapping_version
nbs_reference_version
```

The existing table is keyed by `color_id`; NBS hierarchy fields can be joined when needed for reporting or feature rollups without changing the relational key.

## 5. Recommended code changes

### 5.1 Apply the approved input window

Use the half-open interval:

```text
created_at >= 2024-08-01
created_at <  2024-12-01
```

This matches the approved Instagram/Twitter input window and avoids date-boundary ambiguity.

### 5.2 Add run lineage

The builder should:

- accept an explicit registered `run_id` for controlled runs;
- optionally create a run record for manual execution;
- insert the same UUID into `platform_color_signal.run_id`;
- record source tables, date window, and mapping versions in `runs.params_json`.

The current builder inserts `run_id = NULL`; this should be corrected before production use.

### 5.3 Join engagement metrics

Join `social_post_metrics` by `post_id` and calculate a documented weighted engagement measure. The formula must be versioned, for example:

```text
weighted_engagement =
    like_count * w_like
  + comment_count * w_comment
  + reply_count * w_reply
  + repost_count * w_repost
  + quote_count * w_quote
  + save_count * w_save
  + share_count * w_share
  + view_count * w_view
```

The weights should be stored in run parameters or a configuration table. Do not silently invent weights in SQL.

### 5.4 Calculate time-series metrics

Aggregate daily platform/color rows first, then calculate:

- `velocity_score` — rate of change in mentions or weighted engagement;
- `persistence_score` — duration or share of active days;
- `spike_flag` — governed threshold-based indicator;
- `lead_lag_index` — only if a documented runway comparison is available.

The current builder leaves these fields NULL and therefore cannot produce complete adoption-curve classifications.

### 5.5 Handle sentiment honestly

All currently checked extraction sentiment values are NULL. Therefore:

- keep `avg_sentiment` NULL until a valid sentiment source is populated; or
- calculate sentiment from an approved text-sentiment pipeline and record its version.

Do not replace missing sentiment with zero.

### 5.6 Use safe upserts

The existing unique key is:

```text
(platform_id, color_id, time_bucket_start, run_id)
```

The builder should use `ON CONFLICT` against this key so rerunning the same UUID updates the same signal version rather than inserting duplicates.

## 6. Other concerns

### Date semantics

Use `social_posts.created_at` as the observation date for this signal unless the experiment explicitly defines another timestamp. Retain `captured_at` and `extracted_at` as lineage metadata rather than substituting them for the post date.

### Platform identity

Confirm the platform names and IDs used by the feature builder. The current source contains Twitter/X and Instagram records; platform naming must be normalized consistently.

### Extraction coverage

Only 9,366 of the 23,747 target-window posts have extraction rows. The resulting coverage rate must be reported rather than interpreted as absence of social interest.

### Duplicate and snapshot behavior

Metrics are available for the target-window posts, but the builder must verify one intended metric record per post or define how multiple snapshots are aggregated. Otherwise engagement can be double-counted.

### Missingness policy

The signal builder must distinguish:

```text
zero observed engagement
missing metric
no extraction
unmapped color
outside feature window
```

These states should not all be represented as numeric zero.

### Feature-window alignment

The approved feature window is August 1–November 30, 2024. The current engineered-feature builder previously generated October 7–November 4, 2024 from runway dates. The feature-builder window must be revised or parameterized so social, Trends, and runway inputs use the same experiment window.

### Outcome leakage

Editorial and retail records from January 1–July 31, 2025 remain validation `Y`. They should not be joined into the same SS2025 platform signal or engineered-feature input build.

## 7. Acceptance criteria before rebuilding engineered features

`platform_color_signal` is ready when:

| Check | Required result |
|---|---|
| Target-window filter | Aug 1–Nov 30, 2024 applied |
| NBS color linkage | All populated IDs valid in `color_canonical` |
| Run lineage | Valid registered `run_id` on every row |
| Engagement | Metrics joined with versioned formula |
| Velocity/persistence | Calculated or explicitly documented as unavailable |
| Sentiment | Populated from valid source or explicitly NULL |
| Upsert | Uses the existing unique key |
| Extraction coverage | Reported by platform and date |
| Missingness | States are distinguished and documented |
| Duplicate checks | No duplicate platform/color/day/run grains |

## 8. Final recommendation

The reference tables are available, and the color IDs are currently NBS-valid. The main work is implementation hardening:

1. revise the builder for the approved date window;
2. add run lineage;
3. join engagement metrics;
4. calculate time-series metrics;
5. preserve honest missingness for sentiment and extraction coverage;
6. use safe upserts;
7. validate the signal layer;
8. rebuild `engineered_features` with a new UUID.

Only after these checks pass should the model-training stage proceed.
