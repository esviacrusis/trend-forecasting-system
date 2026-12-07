# Platform Color Signal Stage 1 Output — Source Profile

**Completed:** 2026-12-01 19:28:26 PST  
**Scope:** Read-only profile of social source tables and NBS reference data  
**Database action:** None; no signal rows inserted

## 1. Stage 1 decision

Stage 1 is complete. The required source tables and the 267-color NBS reference are available. The target-window data is sufficient to build a first NBS-aligned signal base, subject to the extraction-coverage and sentiment limitations documented below.

`platform_color_signal` remains empty and the current builder must be revised before execution.

## 2. Source table counts

| Table | Rows |
|---|---:|
| `social_posts` | 62,242 |
| `social_post_extractions` | 19,276 |
| `social_post_metrics` | 62,242 |
| `platform_color_signal` | 0 |
| `color_canonical` | 267 |

## 3. Platform and date coverage

| Platform | Total posts | Target-window posts | First post | Last post |
|---|---:|---:|---|---|
| Twitter/X | 53,661 | 19,084 | 2023-08-01 | 2025-11-30 |
| Instagram | 8,581 | 4,663 | 2024-08-01 | 2025-11-30 |
| **Total** | **62,242** | **23,747** |  |  |

Approved target window:

```text
2024-08-01 inclusive through 2024-12-01 exclusive
```

## 4. Extraction coverage

| Check | Result |
|---|---:|
| Total extraction rows | 19,276 |
| Distinct extracted posts | 19,276 |
| Extraction rows with color IDs | 19,276 |
| Extraction rows with sentiment | 0 |
| Target-window posts with extraction | 9,366 |
| Target-window exploded color observations | 54,617 |
| Target-window distinct color IDs | 266 |
| Invalid target-window color IDs | 0 |

Target-window extraction coverage is approximately **39.4%** of the 23,747 social posts. This must be reported as extraction coverage; it must not be interpreted as absence of color interest for posts without extraction rows.

## 5. Engagement metric coverage

| Check | Result |
|---|---:|
| Target-window metric rows | 23,747 |
| Target-window rows with positive engagement values | 23,745 |
| Target-window rows with zero/empty engagement sum | 2 |

The engagement source is available and can be joined by `post_id`. The weighted-engagement formula still requires explicit versioning before publication.

## 6. NBS alignment result

The target-window extraction color IDs were checked against `color_canonical`:

- canonical reference rows: **267**;
- observed target-window color IDs: **266**;
- invalid color IDs: **0**.

The missing one canonical color is not a data-quality failure; it simply was not observed in the target-window social extractions.

The signal builder should use `color_id` as the relational key and obtain NBS number and hierarchy values through `color_canonical`.

## 7. Stage 1 concerns carried forward

- `platform_color_signal` is empty.
- `build_platform_color_signal.py` does not currently apply the approved date window.
- The current builder does not join `social_post_metrics`.
- The current builder leaves engagement-derived metrics, velocity, and persistence unpopulated.
- Extraction sentiment is unavailable and should remain NULL unless a valid sentiment pipeline is added.
- A valid registered `run_id` must be added to every signal row.
- The existing unique key must be used for safe upserts.

## Stage 1 exit criteria

| Check | Result |
|---|---|
| Source tables available | Pass |
| Platform scope available | Pass: Instagram and Twitter/X |
| Target-window posts available | Pass: 23,747 |
| Color extraction available | Pass: 9,366 target-window posts |
| Engagement metrics available | Pass: 23,747 target-window rows |
| NBS reference available | Pass: 267 rows |
| NBS color-ID validity | Pass: 0 invalid IDs |
| Extraction coverage documented | Pass: approximately 39.4% |
| Sentiment coverage | Gap: 0 populated extraction sentiment values |
| `platform_color_signal` populated | No; Stage 2 required |
| Database changes performed | No |

## Stage 1 decision

Proceed to **Stage 2 — build the NBS-aligned daily signal base** with the approved date filter, registered run ID, valid `color_id` linkage, and source-lineage fields.
