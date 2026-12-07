# Platform Color Signal Stage 4 Output — Publication and Validation

**Completed:** 2026-12-01 20:57:58 PST  
**Run ID:** `87a5c879-84f6-4b39-aa0c-3568b94e3f83`  
**Database action:** Validated rows published to `platform_color_signal`

## 1. Publication result

The Stage 3 enriched daily platform signal was published using the existing unique key:

```text
(platform_id, color_id, time_bucket_start, run_id)
```

Rows inserted/upserted:

```text
22,789
```

## 2. Validation summary

| Check | Result |
|---|---:|
| Published rows | 22,789 |
| Distinct color IDs | 266 |
| Platforms | 2 |
| Date range | 2024-08-01 through 2024-11-30 |
| Rows with target run ID | 22,789 |
| Invalid color IDs | 0 |
| Duplicate platform/color/day/run grains | 0 |
| Weighted-engagement rows | 22,789 |
| Velocity rows | 22,789 |
| Persistence rows | 22,789 |
| Sentiment rows | 0 |

Platform distribution:

| Platform | Rows |
|---|---:|
| Twitter/X | 11,900 |
| Instagram | 10,889 |

## 3. Interpretation

The platform signal layer is now available for the approved August–November 2024 feature window and is linked to a valid registered run ID. NBS validity and unique-grain checks passed.

Sentiment remains NULL because no source extraction sentiment values were available. The weighted-engagement, velocity, persistence, and spike metrics use the documented `platform_signal_mvp_v1` heuristic and require later calibration before production use.

## 4. Run status

The platform-signal run remains open until the downstream engineered-feature rebuild and comparison pass:

```text
run_id: 87a5c879-84f6-4b39-aa0c-3568b94e3f83
finished_at: NULL
```

## Stage 4 decision

Stage 4 validation passed. Proceed to **Stage 5 — rebuild `engineered_features` with a new feature-build run ID and compare the result with the existing 80-row baseline**.
