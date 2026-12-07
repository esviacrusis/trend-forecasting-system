# SS2024 Stage 0 Source-Coverage Inventory

**Execution date:** 2026-12-02  
**Status:** Complete; read-only inventory

## Scope

This inventory checks whether the database contains the five evidence domains needed to construct an SS2024 modeling package:

```text
Vogue/runway + social media + Google Trends + editorial + retail
```

The expected SS2024 pre-forecast social and trends window was treated as August 1–November 30, 2023. SS2024 outcomes would normally be evaluated in the following 2024 selling period, but the current database does not expose a confirmed SS2024 editorial or retail outcome key.

## Inventory results

| Domain | Relevant table(s) | Observed coverage | Status |
|---|---|---:|---|
| Vogue/runway shows | `shows` | 20 Spring 2024 shows | Available |
| Vogue/runway looks | `looks` | 1,020 SS2024 looks | Available |
| Runway color presence | `runway_color_presence` | 3,918 rows; 222 colors; 1,020 looks | Available |
| Social source posts | `social_posts` | 16,885 posts from Aug 1–Nov 30, 2023 | Available |
| Social color extraction | `social_post_extractions` | 0 linked extractions for that post window | Missing for SS2024 |
| Google Trends time series | `google_trends_timeseries` | 221 rows; 13 colors; Aug 6–Nov 26, 2023 | Available |
| Google Trends signals | `trends_signal` | 13 rows; Aug 1–Nov 30, 2023 | Available |
| Editorial outcomes | `editorial_ground_truth` | 5 total rows; no SS2024 key | Not confirmed |
| Retail source | `retail_products` / `retail_product_colors` | 212,047 products; scraped Aug–Sep 2026 | Not confirmed for SS2024 |

## Runway findings

- The `shows` table contains 20 `Spring` / `2024` rows.
- The `looks` table contains 1,020 looks linked to those shows.
- `runway_color_presence` contains 3,918 SS2024-linked rows across 222 colors and 1,020 looks.
- The SS2024 show records currently have null `show_date` values, so calendar-date validation will require source metadata or an approved schedule reference.

## Social findings

- The expected August–November 2023 social-post window contains 16,885 rows in `social_posts`.
- No `social_post_extractions` rows currently link to those SS2024-window posts.
- Social source availability therefore does not yet mean social color features are available for SS2024.

## Google Trends findings

- Google Trends data exists for the expected pre-forecast window.
- `google_trends_timeseries` contains 221 rows covering 13 colors.
- `trends_signal` contains 13 rows covering the same window.
- NBS color alignment and run lineage must be checked in the next stage before feature construction.

## Outcome findings

- The current `editorial_ground_truth` table contains 5 rows from the recent SS2025 validation work and has no season/year columns for confirming SS2024.
- The current retail tables do not expose a season/year outcome key. Their database `scraped_at` dates are in August–September 2026, so they cannot be assumed to represent SS2024 outcomes.
- SS2024 outcome validation is therefore not available from the current database inventory.

## Stage 0 decision

SS2024 is suitable for a staged **input-data audit and partial feature preparation** because runway, social posts, and Google Trends records exist. It is not yet suitable for a complete outcome-based supervised-learning package because:

1. social color extractions are missing;
2. editorial SS2024 outcomes are not identified; and
3. retail SS2024 outcomes are not identified.

No database changes were made.

## Recommended staging sequence

1. Stage 1 — validate SS2024 runway/NBS coverage and run lineage.
2. Stage 2 — resolve social-post extraction coverage for the 16,885 SS2024-window posts.
3. Stage 3 — validate Google Trends NBS alignment and feature-window consistency.
4. Stage 4 — audit whether any editorial and retail files can be identified as SS2024 outcomes.
5. Stage 5 — build an SS2024 feature handoff only for domains with verified coverage.
6. Stage 6 — decide whether SS2024 can be used for outcome-based training or only as an input-season comparison.

Next authorized action: **SS2024 Stage 1 — runway/NBS coverage audit.**
