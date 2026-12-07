# Chapter 4 → Part 2 — SS2026 Vogue Execution Log

**Execution date:** 2026-12-04  
**Purpose:** Preserve the step-by-step audit trail for SS2026 Vogue staging and ingestion preparation  
**Current status:** Staging and lineage preparation complete; target-table ingestion pending

## 1. Source and scope

| Item | Value |
|---|---|
| Source file | `Vogue_Images_Color_Ext_prominence_vogue-ss2026-20261203_filtered_v2_reconciled_with_prominence.csv` |
| Season | `SS2026` |
| Database season | `Spring` |
| Year | `2026` |
| Source rows | 4,227 |
| Brands | 19 |
| Look/image identities | 1,042 |
| Feature window | 2025-08-01 through 2025-11-30 |
| Forecast cutoff | 2025-11-30 |

## 2. Completed actions

### Action 1 — Source readiness review

- Confirmed the new file is SS2026-only.
- Confirmed 4,227 rows, 19 brands, and 1,042 look/image identities.
- Confirmed `prominence_score` is numeric for all rows.
- Confirmed NBS numbers, L1, L3, mapping status, and confidence are populated.
- Identified 45 blank NBS L2 values.

**Artifact:** `files/stage0output_ch4_part2_ss2026_vogue_source_readiness_20261204.md`

### Action 2 — NBS completion

- Queried the authoritative `color_canonical` table read-only.
- Resolved NBS number 81 to:
  - L1: `Brown`
  - L2: `Yellowish brown`
  - L3: `Dark grayish yellowish brown`
- Normalized the source alias `Dark grayish yellow brown` to the canonical L3 name.
- Added `NBS-SP-440` as the reference version.
- Added `nbs-only-reset-20261130` as the mapping version.

**Artifacts:**

- `files/stage3output_vogue_ss2026_nbs_l2_completed_20261204.csv`
- `files/stage3output_vogue_ss2026_nbs_l2_completed_20261204.md`

### Action 3 — Show/look identity generation

- Checked the database for existing SS2026 `shows` and `looks` rows.
- Found zero existing SS2026 shows and zero existing SS2026 looks.
- Generated 19 deterministic show UUID5 values.
- Generated 1,042 deterministic look UUID5 values.
- Preserved `show_key_simulated` and `look_key_simulated` for reproducibility.

**Artifacts:**

- `files/stage1output_vogue_ss2026_show_look_ids_20261204.csv`
- `files/stage1output_vogue_ss2026_show_look_crosswalk_20261204.csv`
- `files/stage1output_vogue_ss2026_show_look_ids_20261204.md`

### Action 4 — Show-date enrichment

- Applied the user-provided SS2026 show dates and cities by brand.
- Populated all 4,227 staged rows with the corresponding show date.
- Preserved June dates for Jacquemus and The Row.
- Preserved the supplied date provenance as staging metadata.

**Artifacts:**

- `files/stage1output_vogue_ss2026_show_look_ids_with_show_dates_20261204.csv`
- `files/stage1output_vogue_ss2026_show_look_ids_with_show_dates_20261204.md`

### Action 5 — Manual ingestion run creation

- Checked for an existing matching SS2026 Vogue ingestion run; none existed.
- Created one new record in `public.runs`.
- Captured UUID:

```text
f412fc8b-1843-438a-8700-6b532689d16a
```

- Stored source label, source file, season/year, feature window, cutoff, and source counts in `runs.params_json`.
- Left the run open because target-table ingestion is pending.

### Action 6 — UUID lineage staging

- Preserved the original source label `vogue-ss2026-20261203` in `source_run_label`.
- Replaced the staged target `run_id` value with the registered PostgreSQL UUID.
- Added `ingested_run_id` with the same UUID for the future `shows` load.
- Verified all 4,227 rows carry the same registered UUID.

**Artifacts:**

- `files/stage1output_vogue_ss2026_with_ingestion_run_uuid_20261204.csv`
- `files/stage1output_vogue_ss2026_ingestion_run_uuid_20261204.md`

### Action 7 — Presence load construction and duplicate-key resolution

- Mapped every source NBS number to the authoritative numeric `color_id` using the local NBS canonical reference.
- Found 172 duplicate database natural-key groups and 175 extra source rows after canonical mapping. These were caused by distinct source labels resolving to the same NBS/canonical color for the same show, look, and run.
- Applied the documented aggregation policy: retain the maximum `prominence_score` and sum `occurrences`.
- Generated a deterministic UUID5 `presence_id` from `(show_id, look_id, color_id, run_id)`.
- Preserved all contributing source row IDs and values in a separate aggregation audit crosswalk.

**Artifacts:**

- `files/stage4output_vogue_ss2026_runway_color_presence_load_20261204.csv` — 4,052 database-ready natural-key rows;
- `files/stage4output_vogue_ss2026_runway_color_presence_aggregation_audit_20261204.csv` — source-to-final aggregation trace;
- `files/stage4output_vogue_ss2026_runway_color_presence_load_20261204.md` — validation report.

## 3. Database changes made

Exactly one database write was performed:

| Table | Change |
|---|---|
| `runs` | Created one open SS2026 Vogue staging/ingestion run record |

## 4. Database changes not made

No rows were inserted or updated in:

- `shows`;
- `looks`;
- `runway_color_presence`;
- `engineered_features`; or
- `model_predictions`.

No source CSV was overwritten.

Stage 4 created load artifacts only; it did not insert target-table rows.

## 5. Current lineage map

| Future target | Column | Value |
|---|---|---|
| `shows` | `ingested_run_id` | `f412fc8b-1843-438a-8700-6b532689d16a` |
| `looks` | `run_id` | `f412fc8b-1843-438a-8700-6b532689d16a` |
| `runway_color_presence` | `run_id` | `f412fc8b-1843-438a-8700-6b532689d16a` |

## 6. Stage 4 result and next controlled action

Stage 4 presence-load construction is complete. The load file contains 4,052 unique natural keys, 4,052 unique UUID5 presence IDs, and no blank required fields. The aggregation audit preserves the 175 collapsed source rows.

The schema-safe `shows` load file was also created. It contains 19 show rows with `source = vogue`, database `season = Spring`, `year = 2026`, `collection_type = ready-to-wear`, populated show dates, and the registered `ingested_run_id`.

An enriched staging version was created with `show_city`, `fashion_week`, and `fashion_week_source`. September–October presentations were assigned to New York, London, Milan, or Paris Fashion Week based on the supplied city/date reference. The June Jacquemus and The Row presentations were labeled `Paris presentation — June 2025` rather than being incorrectly classified as September–October fashion-week events.

**Fashion-week enrichment artifact:**

- `stage4output_vogue_ss2026_shows_enriched_staging_20261204.csv` — 19 rows with populated fashion-week metadata;
- `stage4output_vogue_ss2026_shows_fashion_week_20261204.md` — mapping report.

**Additional Stage 4 artifacts:**

- `stage4output_vogue_ss2026_shows_load_20261204.csv` — 19 show rows;
- `stage4output_vogue_ss2026_shows_load_20261204.md` — source-field and completeness report.

The missing `looks` load file was then created from the staged look IDs. It contains 1,042 unique looks with valid `look_id`, `show_id`, `look_number`, `s3_uri`, and `run_id` values. Look numbers were cross-checked between the numeric `source_post_id` suffix and `media_index`. The supplied S3 convention was applied using `2026/Spring/<designer>/<source_post_id>.jpg`.

**Looks artifacts:**

- `stage4output_vogue_ss2026_looks_load_20261204.csv` — 1,042 look rows;
- `stage4output_vogue_ss2026_looks_load_20261204.md` — validation report.

Stage 4 load construction is now complete for all three target areas: 19 `shows` rows, 1,042 `looks` rows, and 4,052 `runway_color_presence` rows. Required fields are populated, UUIDs are valid, and no duplicate target natural keys remain in the staged files.

Stage 5 offline pre-ingestion validation was executed. The checks passed for required columns, UUID formats, uniqueness, cross-file show/look references, SS2026 scope, prominence ranges, S3 URI format, NBS-to-color-ID alignment, NBS version metadata, and fashion-week enrichment. The report records the result as PASS.

At the initial execution attempt, live database checks were not completed because the configured RDS hostname was not resolvable in this execution environment. The user subsequently restored connectivity in the working VS Code terminal and reran the read-only live validator successfully.

The read-only live validation script was prepared for execution from the user’s working VS Code terminal, where `psql` successfully connected to the `postgres` database:

- `scripts/stage5_live_validate_vogue_ss2026.py`

It checks the registered run UUID, existing show/look/presence conflicts, canonical color references, and NBS reference values. It performs no database writes.

The user executed the live validator from the working VS Code terminal after restoring PostgreSQL connectivity. Result: `status=PASS failures=0`. The generated report is `stage5output_ch4_part2_ss2026_vogue_live_database_validation_20261204.md`. Stage 5 is complete; Stage 6 controlled ingestion is now the next action, subject to explicit authorization.

**Stage 5 artifact:**

- `stage5output_ch4_part2_ss2026_vogue_pre_ingestion_validation_20261204.md` — offline validation report.

The next action is controlled ingestion of the validated `shows`, `looks`, and `runway_color_presence` load files.

**Stage 6 script:**

- `scripts/stage6_ingest_vogue_ss2026.py`

The script performs one transaction in the order `shows` → `looks` → `runway_color_presence`, verifies post-insert counts and foreign-key relationships, and closes the registered `runs` record only after all checks pass. If any check fails, the transaction rolls back and the run remains open.

The user executed Stage 6 from the PostgreSQL-connected VS Code terminal. Result: `status=PASS`. The transaction completed successfully and the registered run was closed after post-ingestion count and foreign-key verification.

**Stage 6 artifact:**

- `stage6output_ch4_part2_ss2026_vogue_ingestion_20261204.md` — ingestion and post-load verification report.

```text
Chapter 4 → Part 2 → Stage 4
Build the shows and runway_color_presence load files.
```

## Execution record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 2 — Vogue SS2026 Runway Staging and Ingestion
Stage: Stage 6 — Controlled ingestion
Status: Complete; transactional ingestion passed and the run was closed
Next action: Post-ingestion review and downstream SS2026 feature-window validation
```
