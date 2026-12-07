# EXECUTION STRUCTURE — CHAPTER 4 → PART 2

## Vogue SS2026 Runway Staging and Ingestion

**Version:** 1.3  
**Date:** 2026-12-04  
**Status:** New staging plan; no ingestion executed  
**Source file:** `Vogue_Images_Color_Ext_prominence_vogue-ss2026-20261203_filtered_v2_reconciled_with_prominence.csv`  
**Target tables:** `public.shows`, `public.runway_color_presence`

## 1. Purpose

This revised plan uses the newly reconciled SS2026 file as the primary staging source. Because the file already contains source identities, simulated show/look keys, prominence values, and NBS mappings, the process is reduced to one unified Part with six execution stages.

```text
reconciled SS2026 Vogue file
        → scope and readiness validation
        → database identity resolution
        → prominence and NBS lineage validation
        → shows/runway load-file construction
        → pre-ingestion validation
        → controlled ingestion authorization and load
```

This Part is downstream of **Chapter 4 → Part 1 — SS2026 Scope and Leakage Freeze**.

## 2. Confirmed source profile

| Field or measure | Result | Treatment |
|---|---:|---|
| Rows | 4,227 | Preserve source grain for runway observations |
| Season/year | `SS2026` / `2026` | Normalize to database season policy, likely `Spring` / `2026` |
| Brands | 19 | Produce 19 show candidates |
| Post/image identities | 1,042 | Produce 1,042 look candidates |
| `source_post_id` | 4,227 populated | Preserve as source lineage |
| `post_url` | 19 show groups populated | Use for show source URL |
| `show_key_simulated` | 19 unique | Use as show identity crosswalk |
| `look_key_simulated` | 1,042 unique | Use as look identity crosswalk |
| `source_level` | Populated | Validate against table policy |
| `occurrences` | Populated | Validate definition and type |
| `prominence_score` | 4,227 numeric values | Validate provenance; no new derivation stage |
| Local color IDs | 47 unique | Preserve relational color mapping |
| NBS numbers | 236 unique | Validate against authoritative NBS reference |
| NBS L2 | 45 blank | Review and document null/parent policy |
| NBS status | All `Mapped` | Validate status against lookup |
| NBS confidence | Populated | Preserve as ranking proxy, not calibrated probability |
| Mapping/reference versions | Blank | Populate before final load or retain controlled metadata in staging |
| `show_id` / `look_id` | Blank | Resolve deterministically |
| `created_at` | Blank | Assign ingestion timestamp only |
| Source run label | `vogue-ss2026-20261203` | Crosswalk to a registered database UUID |

## 3. Target grain

The source must produce two distinct outputs:

```text
shows:
    one row per normalized brand × season × year
    expected: 19 rows

runway_color_presence:
    one row per show × look × color observation
    expected: source-observation grain, subject to validation
```

## 4. Revised staging stages

### Stage 0 — Source scope and readiness validation

**Actions:**

- confirm the new reconciled file as the authoritative SS2026 source;
- verify all 4,227 rows are `SS2026` / `2026`;
- confirm 19 brands and 1,042 look/image identities;
- confirm `prominence_score` is numeric for every row;
- confirm NBS status and mapping fields are populated; and
- preserve the source file unchanged.

**Output:** Stage 0 source-readiness report.

### Stage 1 — Resolve database identities and lineage

**Actions:**

- normalize brand names and database season value;
- check existing `shows` and `looks` records before creating identities;
- map `show_key_simulated` to one stable `show_id` per brand/season/year;
- map `look_key_simulated` to one stable `look_id` per image/look identity;
- generate deterministic UUID5 values only when no matching database identity exists;
- create a registered ingestion run and crosswalk the source run label to its UUID; and
- preserve all simulated keys for auditability.

**Output:** Show/look/run identity crosswalk.

### Stage 2 — Validate prominence and observation fields

The new file already contains `prominence_score`, so this stage validates rather than generates it.

**Actions:**

- confirm all prominence values are numeric and within the expected range;
- document the calculation method from the source extraction process;
- confirm whether the values are authoritative CV output or a proxy;
- validate `occurrences` and `source_level`; and
- preserve the source method and notes in staging metadata.

**Output:** Prominence and observation-field validation report.

### Stage 3 — Validate NBS completeness and versions

**Actions:**

- validate every NBS number against the 267-color NBS reference;
- review the 45 rows with blank NBS L2 values;
- confirm whether L2 is intentionally unavailable or can be derived from the NBS hierarchy;
- validate L1/L2/L3 parent consistency;
- assign `nbs_mapping_version`; and
- assign `nbs_reference_version`.

**Output:** NBS validation report and exception queue.

### Stage 4 — Build database load files

Create two load files from the validated crosswalk and source rows.

#### `shows` load file

One row per brand/season/year:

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

One row per source observation:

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

Show dates remain an explicit metadata decision. They must come from an approved source or be accepted as nullable; they must not be fabricated from ingestion time.

**Output:** Shows load file, runway-color-presence load file, and crosswalk.

### Stage 5 — Pre-ingestion validation and authorization

**Checks:**

- exactly one show row per normalized brand/season/year;
- no duplicate show or look IDs;
- valid UUID format for all generated IDs;
- all runway rows reference a valid staged show and look;
- no SS2024 or SS2025 rows are present;
- prominence values pass range and method checks;
- NBS values pass hierarchy and reference checks;
- mapping and reference versions are populated;
- source run label is tied to a registered database UUID; and
- unresolved show dates and NBS L2 values have approved dispositions.

After the checks pass, authorize the controlled load.

**Output:** Pre-ingestion approval report.

### Stage 6 — Controlled ingestion and post-load verification

**Actions:**

- ingest the approved `shows` file first;
- verify show identity resolution;
- ingest `runway_color_presence` second;
- verify foreign-key linkage to `shows` and `looks`;
- record inserted, updated, skipped, and rejected counts;
- verify SS2026 row counts and NBS coverage; and
- preserve the final source-to-database crosswalk.

This stage requires separate user confirmation and is not executed by this plan.

## 5. Remaining decisions before Stage 1

The new file resolves most of the previous raw-file gaps. Before execution, the following decisions remain:

1. Whether the database season value should be `Spring` while the source label remains `SS2026` in lineage.
2. Whether `show_id` and `look_id` should be deterministic UUID5 values when no matching records exist.
3. Whether the supplied `prominence_score` is authoritative or a documented proxy.
4. How to handle the 45 blank NBS L2 values.
5. Which NBS mapping and reference versions should be recorded.
6. Whether `show_date` is available from an approved Vogue source or remains nullable.

## 6. Execution boundaries

- No source file is overwritten.
- No database schema change is required by this plan.
- No editorial or retail outcome is added to the feature inputs.
- No engineered features are built in this Part.
- No model prediction is generated.
- No database ingestion occurs until Stage 6 is authorized.

## 7. Execution record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 2 — Vogue SS2026 Runway Staging and Ingestion
Stage: Stage 0 — Source scope and readiness validation
Status: Planned; revised staging plan finalized
Next action: Confirm and execute Stage 0
```

## 8. Version history

| Version | Date | Change |
|---|---|---|
| 1.3 | 2026-12-04 | Replaced the prior six-stage plan with a revised six-stage plan based on the new reconciled file containing populated prominence values. |
