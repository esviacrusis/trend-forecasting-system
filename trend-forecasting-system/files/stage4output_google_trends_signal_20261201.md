# Google Trends Stage 4 Output — `trends_signal`

**Stage:** 4 — Build and publish `trends_signal`  
**Run date:** 2026-12-01  
**Status:** COMPLETE / PASSED  
**Signal-build run ID:** `0a0f3293-1f3e-4830-8df4-420c10cae584`  
**Source timeseries run ID:** `749168bd-3761-4e72-b9d0-5ca13c2d6051`

## 1. Stage 4 objective

Aggregate the validated weekly Google Trends observations into one signal row per canonical NBS color for the approved SS2025 input window, then publish the result to `trends_signal` with controlled run lineage.

## 2. Signal formulas

The signal uses the 221 validated Stage 3 date/color observations.

| Field | Rule |
|---|---|
| `search_score` | Mean weekly `interest_index` for the color across the 2024-08-01 to 2024-11-30 window. |
| `diffusion_speed` | Linear-regression slope across weekly observations divided by 100, producing normalized interest units per week. |
| `time_to_peak_days` | Days from 2024-08-01 to the earliest weekly observation with the color’s maximum interest index. |
| `persistence_metric` | Positive-interest weeks divided by total observed weeks. Zero-interest weeks are retained as observations. |
| `confirmation_flag` | `false` for all rows because this is a Google Trends-only signal and does not include runway or social confirmation. |
| `runway_prominence` | NULL by design. Runway prominence is sourced independently. |
| `social_score` | NULL by design. Social score is sourced independently. |

Formula version: `google_trends_signal_weekly_v1`.

## 3. Output profile

Output: `files/stage4output_google_trends_signal_20261201.csv`

- Signal rows: **13**
- Canonical colors: **13**
- Window: **2024-08-01 through 2024-11-30**
- Search-score rows populated: **13**
- Diffusion-speed rows populated: **13**
- Peak-timing rows populated: **13**
- Persistence rows populated: **13**
- Confirmation flags true: **0**
- Runway-prominence rows populated: **0**
- Social-score rows populated: **0**

## 4. Database publication validation

The live `trends_signal` table contains the 13 rows under signal-build run `0a0f3293-1f3e-4830-8df4-420c10cae584`.

| Check | Result |
|---|---:|
| Published rows | 13 |
| Distinct canonical colors | 13 |
| Invalid color IDs | 0 |
| Duplicate `color_id + window_start + window_end + run_id` grains | 0 |
| Search-score rows | 13 |
| Diffusion-speed rows | 13 |
| Time-to-peak rows | 13 |
| Persistence rows | 13 |
| Runway/social fields populated | 0 / 0 |
| Run status | `passed` and closed |

## 5. Interpretation and limitation

This is a valid Google Trends amplifier signal for the engineered-feature input window. It is not a complete cross-source confirmation signal because runway and social metrics are intentionally not copied into this table. The feature builder obtains those signals from their own source tables.

The output is based on 13 colors present in the source package, not all 267 NBS colors. Colors without Google Trends observations remain absent from this signal build and will produce NULL Google Trends features downstream unless a later source package expands coverage.

## 6. Stage 4 decision

**Proceed to Stage 5.** Stage 5 will validate the complete Google Trends handoff against `engineered_features`, confirm the new signal window is consumed, and document any remaining source-coverage gaps before rebuilding features.

## 7. Traceability

- Stage 0: `files/stage0output_google_trends_scope_policy_20261201.md`
- Stage 1: `files/stage1output_google_trends_source_profile_20261201.md`
- Stage 2: `files/stage2output_google_trends_timeseries_nbs_weekly_20261201.csv`
- Stage 3: `files/stage3output_google_trends_timeseries_load_20261201.csv`
- Stage 4 output: `files/stage4output_google_trends_signal_20261201.csv`
- Stage 4 build script: `scripts/stage4_build_google_trends_signal.py`
- Stage 4 publish SQL: `scripts/stage4_publish_google_trends_signal.sql`
