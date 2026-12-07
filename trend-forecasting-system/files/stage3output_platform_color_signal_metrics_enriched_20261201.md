# Platform Color Signal Stage 3 Output — Metrics Enriched

**Run ID:** `87a5c879-84f6-4b39-aa0c-3568b94e3f83`  
**Metric version:** `platform_signal_mvp_v1`  
**Database action:** CSV staging only; no rows inserted into `platform_color_signal`.

## Metric definitions

```text
weighted_engagement = likes + 2*comments + 2*replies + 3*reposts + 3*quotes
                    + 0.01*impressions + 3*saves + 3*shares
                    + 0.01*views + 3*bookmarks + 0.01*video_plays
persistence_score = active_days / 122
velocity_score = clip((last_daily_weighted - first_daily_weighted) / max(first_daily_weighted, 1), 0, 1)
spike_flag = max_daily_weighted >= 3 * average_daily_weighted
```

These are MVP heuristics and must be calibrated before production use.

## Results

- Daily platform/color rows: **22,789**
- Platform/color groups: **526**
- Weighted-engagement rows populated: **22,789**
- Sentiment rows populated: **0**
- Spike-flag rows: **22,401**
- `lead_lag_index`: **not calculated; no governed runway comparison rule**

## Limitations

- Sentiment remains NULL because source sentiment scores are unavailable.
- Velocity and persistence use transparent MVP heuristics and require calibration.
- Publication remains deferred until Stage 4 validation confirms the unique grain, run lineage, metric coverage, and missingness policy.
