# EXECUTION STRUCTURE — CHAPTER 4 → PART 2

## Vogue SS2026 Runway Staging and Ingestion

**Version:** 1.2  
**Date:** 2026-12-04  
**Status:** Finalized staging structure; no ingestion executed  
**Source file:** `Vogue_Images_Color_Ext_prominence_vogue-ss2026-20261203_filtered_v2_reconciled.csv`  
**Target tables:** `public.shows`, `public.runway_color_presence`

## 1. Purpose

This Part defines one unified staging process for the reconciled SS2026 Vogue runway file. The new source already contains most of the derived source, look, and NBS metadata, so a separate raw-file-completion Part is not required.

```text
SS2026 reconciled Vogue file
        → identity and field validation
        → show/look ID resolution
        → prominence and NBS completion
        → shows/runway_color_presence load files
        → validation and authorization
        → controlled ingestion
```

This Part is downstream of **Chapter 4 → Part 1 — SS2026 Scope and Leakage Freeze**. Part 1 remains complete and governs temporal classification and leakage control. This document is the active Vogue runway staging reference.

## 2. Source readiness profile

| Field or measure | Result |
|---|---:|
| Rows | 4,227 |
| Season | `SS2026` |
| Year | `2026` |
| Brands | 19 |
| Distinct post/image identities | 1,042 |
| Distinct simulated show keys | 19 |
| Distinct simulated look keys | 1,042 |
| Local color IDs | 47 |
| Distinct NBS numbers | 236 |
| `source_post_id` | Present |
| `post_url` | Present for 19 show groups |
| `source_level` | Present |
| `occurrences` | Present |
| `show_id` | Blank; must be resolved |
| `look_id` | Blank; must be resolved |
| `prominence_score` | Blank; must be resolved or explicitly proxied |
| NBS L2 | 45 rows blank; requires review or documented null policy |
| NBS mapping/reference version | Blank; must be assigned |
| Source `run_id` | `vogue-ss2026-20261203`; must be crosswalked to a database UUID |

## 3. Show and runway grain

The target grains are different and must remain separate:

```text
shows:
    one row per normalized brand × season × year

runway_color_presence:
    one row per show × look × color observation
```

The 4,227 source rows must not become 4,227 `shows` rows. The expected show-level output is 19 rows, subject to validation. The runway color-presence output retains the source observation grain after `show_id` and `look_id` are resolved.

## 4. Staging stages

### Stage 0 — Confirm source scope and field readiness

**Actions:**

- confirm the reconciled file as the authoritative SS2026 source;
- verify `season = SS2026` and `year = 2026` for every row;
- confirm 4,227 rows, 19 brands, and 1,042 look/image identities;
- confirm source lineage and the source run label; and
- preserve the original file unchanged.

**Output:** Source scope and readiness report.

### Stage 1 — Resolve deterministic show and look IDs

**Actions:**

- normalize each brand name;
- map `show_key_simulated` to one stable `show_id` per brand/season/year;
- map `look_key_simulated` to one stable `look_id` per image/look identity;
- check existing `shows` and `looks` rows before creating IDs;
- generate deterministic UUID5 values only when no matching database identity exists; and
- preserve the source simulated keys as crosswalk fields.

**Output:** Show/look identity crosswalk and enriched staging file.

### Stage 2 — Resolve `prominence_score`

**Actions:**

- check whether the original CV output contains the authoritative prominence value;
- if available, populate the authoritative value;
- if unavailable, calculate a clearly labeled proxy only from approved source fields such as `proportion` and garment confidence;
- preserve `prominence_method` and `prominence_is_proxy`; and
- do not silently treat a proxy as the original prominence score.

**Output:** Prominence decision file and enriched runway staging file.

### Stage 3 — Complete NBS lineage and mapping review

**Actions:**

- retain the existing NBS number and hierarchy values;
- investigate the 45 rows with blank `iscc_nbs_level2`;
- assign the approved NBS mapping version and reference version;
- confirm `nbs_mapping_status` and `nbs_mapping_confidence`; and
- preserve unresolved or intentionally null hierarchy values in an exception report.

**Output:** NBS-validated runway staging file and mapping exception report.

### Stage 4 — Build database load files

Create two separate load files from the validated staging data.

#### `shows` load file

One row per brand/season/year with:

```text
show_id
source
fashion_week
brand
season
year
collection_type
show_url
show_date
ingested_run_id
```

#### `runway_color_presence` load file

One row per show/look/color observation with the approved table columns, including:

```text
presence_id
show_id
look_id
color_id
source_level
prominence_score
occurrences
run_id
iscc_nbs_number
```

**Output:** Shows load file, runway-color-presence load file, and source-to-target crosswalk.

### Stage 5 — Pre-ingestion validation

**Checks:**

- exactly one `shows` row per normalized brand/season/year;
- no duplicate `show_id` values;
- valid UUID format for show, look, presence, and ingestion IDs;
- all runway rows reference a valid staged `show_id`;
- all runway rows reference a valid staged `look_id`;
- all rows are `SS2026` / `2026`;
- no SS2024 or SS2025 rows are present;
- no unresolved prominence values remain unless explicitly approved;
- NBS number and hierarchy consistency is validated;
- source and reference versions are populated; and
- the source run label is crosswalked to a registered database UUID.

**Output:** Pre-ingestion pass/fail report.

### Stage 6 — Ingestion authorization and controlled load

**Actions:**

- review all exceptions and nullable-field decisions;
- confirm the controlled ingestion run record;
- approve the final show/runway load files;
- ingest `shows` first;
- ingest `runway_color_presence` only after show and look foreign keys resolve;
- record inserted, updated, skipped, and rejected counts; and
- perform post-ingestion referential and row-count verification.

**Output:** Final ingestion report and database crosswalk.

This Stage is not authorized or executed by this document.

## 5. Time-constrained decisions

The following values may be engineered under controlled policy:

- deterministic `show_id` and `look_id`;
- `source_level` and `occurrences` using the source grain definition;
- NBS fields through the authoritative lookup;
- ingestion `created_at`; and
- a clearly labeled prominence proxy, if approved.

The following values must not be fabricated:

- actual `show_date`;
- an authoritative Vogue URL when no source URL exists;
- original CV prominence when it cannot be reproduced; and
- a database `run_id` without a registered ingestion run.

## 6. Execution boundaries

- No source file is overwritten.
- No database schema change is required by this Part.
- Editorial and retail outcomes remain outside `engineered_features`.
- This Part does not build engineered features.
- This Part does not generate model predictions.
- Database ingestion occurs only after Stage 6 authorization.

## 7. Execution record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 2 — Vogue SS2026 Runway Staging and Ingestion
Stage: Stage 0 — Confirm source scope and field readiness
Status: Planned; staging structure finalized
Next action: Confirm and execute Stage 0
```

## 8. Version history

| Version | Date | Change |
|---|---|---|
| 1.2 | 2026-12-04 | Replaced the proposed two-part Vogue staging workflow with one unified Part 2 using the reconciled SS2026 source file. |
