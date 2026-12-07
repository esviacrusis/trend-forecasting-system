# Platform Color Signal Stage 2 Output — NBS-Aligned Daily Base

**Completed:** 2026-12-01 19:32:24 PST  
**Run ID:** `87a5c879-84f6-4b39-aa0c-3568b94e3f83`  
**Input window:** 2024-08-01 inclusive through 2024-12-01 exclusive  
**Database action:** Run record created; signal rows not inserted into `platform_color_signal`

## 1. Stage 2 decision

Stage 2 is complete. A staged NBS-aligned daily platform/color base was exported for Instagram and Twitter/X. Every populated color ID joined successfully to `color_canonical`; publication to `platform_color_signal` remains deferred until engagement, time-series metrics, and final validation are complete.

## 2. Output summary

| Metric | Result |
|---|---:|
| Staged daily platform/color rows | 22,789 |
| Platforms | 2 |
| Distinct valid color IDs | 266 |
| Distinct NBS numbers | 266 |
| Date buckets | 122 |
| Source posts represented | 54,617 |
| Exploded color observations | 54,617 |
| Invalid color IDs | 0 |
| Populated sentiment values | 0 |
| Signal table rows inserted | 0 |

Platform distribution:

| Platform | Staged rows |
|---|---:|
| Twitter/X | 11,900 |
| Instagram | 10,889 |

## 3. Fields included

The staging CSV includes:

```text
platform_id
platform_name
color_id
iscc_nbs_number
iscc_nbs_level1
iscc_nbs_level2
iscc_nbs_level3
nbs_mapping_status
nbs_mapping_version
nbs_reference_version
time_bucket_start
time_bucket_end
source_post_count
exploded_color_observation_count
avg_sentiment
source_run_ids
run_id
staging_stage
staging_status
```

## 4. NBS validation

- The source relational key is `color_id`.
- NBS numbers and hierarchy were obtained from `color_canonical`.
- All 22,789 staged rows have valid NBS-linked color IDs.
- No NBS number was inserted directly into `color_id`.
- The observed social window contains 266 of the 267 canonical NBS colors.

## 5. Known limitations carried forward

- `avg_sentiment` is NULL because source extraction sentiment is not populated.
- Engagement metrics have not yet been joined in Stage 2.
- `velocity_score` and `persistence_score` have not yet been calculated.
- The staging row is daily and source-aligned, but it is not yet the final `platform_color_signal` publication shape.

## 6. Stage 2 exit criteria

| Check | Result |
|---|---|
| Approved date filter applied | Pass |
| Instagram and Twitter/X included | Pass |
| NBS canonical join | Pass |
| Invalid color IDs | Pass: 0 |
| Registered run ID attached | Pass |
| Source run lineage retained | Pass where available |
| Daily base exported | Pass: 22,789 rows |
| Signal table populated | No; deferred to Stage 4 |

## Stage 2 decision

Proceed to **Stage 3 — add engagement and time-series metrics**. Do not publish this base directly to the final signal table until Stage 3 and Stage 4 validation pass.
