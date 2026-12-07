# SS2026 Vogue Ingestion Run UUID

**Execution date:** 2026-12-04  
**Status:** Run record created; database ingestion pending  
**Pipeline:** `vogue_ss2026_ingestion`  
**UUID:** `f412fc8b-1843-438a-8700-6b532689d16a`  
**Input:** `files/stage1output_vogue_ss2026_show_look_ids_with_show_dates_20261204.csv`  
**Output:** `files/stage1output_vogue_ss2026_with_ingestion_run_uuid_20261204.csv`

## Lineage mapping

| Target table | Target column | UUID |
|---|---|---|
| `shows` | `ingested_run_id` | `f412fc8b-1843-438a-8700-6b532689d16a` |
| `looks` | `run_id` | `f412fc8b-1843-438a-8700-6b532689d16a` |
| `runway_color_presence` | `run_id` | `f412fc8b-1843-438a-8700-6b532689d16a` |

The source label `vogue-ss2026-20261203` is preserved in `source_run_label`. The target `run_id` column now contains the registered PostgreSQL UUID.

## Scope

- Season: `SS2026` / database season `Spring`
- Year: `2026`
- Source rows: 4,227
- Brands: 19
- Look identities: 1,042
- Feature window: 2025-08-01 through 2025-11-30
- Forecast cutoff: 2025-11-30

## Status

The run record exists in `runs` and remains open because the downstream `shows`, `looks`, and `runway_color_presence` ingestion has not yet been performed.
