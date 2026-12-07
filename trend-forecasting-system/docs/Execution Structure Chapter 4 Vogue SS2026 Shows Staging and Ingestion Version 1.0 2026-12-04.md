# EXECUTION STRUCTURE — CHAPTER 4

## Vogue SS2026 Shows Staging and Ingestion

**Version:** 1.1  
**Date:** 2026-12-04  
**Status:** Staging plan prepared; no database ingestion executed  
**Target table:** `public.shows`  
**Source file:** `Vogue_Images_Color_Ext_prominence_SS2024_SS2025_SS2026_iscc_nbs_combined.csv`

## 1. Purpose

This document defines the data-engineering staging process for extracting the SS2026 Vogue runway-show context from the combined color-prominence CSV and preparing one governed row per brand, season, and year for ingestion into `shows`.

The source file is a color/image-level file, not a show-level file. The process must therefore deduplicate image/color rows into show-level records and must not insert one `shows` row per color or per image.

```text
combined Vogue color/image file
        → SS2026 source subset
        → normalized show keys
        → show identity and metadata resolution
        → shows load file
        → validation and approval
        → controlled shows ingestion
```

## 2. Initial source profile

The file contains 12,817 total rows across three season groups:

| Source group | Rows | Brands | Interpretation |
|---|---:|---:|---|
| SS2024 / 2024 | 4,068 | 19 | Not the current target |
| SS2025 / 2025 | 4,522 | 19 | Existing comparison season |
| Spring / 2026 | 4,227 | 19 | SS2026 target subset |

The SS2026 target subset contains:

- 4,227 color/image rows;
- 19 brands;
- 1,042 distinct `post_id`/image identities;
- 47 local source `color_id` values; and
- a populated source `run_id` value.

The following SS2026 fields are blank in the source subset:

| Field | Status | Impact |
|---|---|---|
| `show_id` | Blank | Must be resolved or generated deterministically. |
| `look_id` | Blank | Not required for the `shows` table, but needed later for runway look linkage. |
| `source_post_id` | Blank | Must be derived from a stable source identity or retained as an exception. |
| `post_url` | Blank | Show-level source URL must be supplied or explicitly left nullable. |
| `image_url` | Blank | Not required for `shows`; retain in the look-level staging process. |
| `created_at` | Blank | Must be assigned from controlled ingestion metadata, not inferred as the show date. |
| `fashion_week` | Blank | Must be enriched or left nullable according to schema policy. |
| `collection_type` | Blank | Must be enriched or left nullable according to schema policy. |
| `iscc_nbs_number` and NBS fields | Blank | Not required for `shows`; resolve in runway color staging. |

## 3. Show-grain rule

The target grain is:

```text
one row per normalized brand × season × year
```

For this target, the expected show count is **19 SS2026 show rows**, not 4,227 rows.

The source `post_id` and `image_key` identify image/look-level records. They must not be used to create multiple show records for the same brand, season, and year.

## 4. Part 1 — Raw File Completion and Derived Metadata

Given the time constraint, the first part of this staging process creates controlled derived values for fields that can be engineered from the raw CSV. It must clearly distinguish derived values from authoritative source facts.

### Part 1 — Stage 0: Derivation policy freeze

Confirm which fields may be generated, which may be looked up, and which must remain unresolved.

**Output:** Approved derivation policy.

### Part 1 — Stage 1: Generate deterministic show identity

Create one stable show key per normalized brand, season, and year.

**Actions:**

- normalize brand names;
- normalize the source `Spring` season and year `2026`;
- create `show_key = normalized_brand|Spring|2026`;
- check existing `shows` rows before creating new IDs; and
- generate deterministic UUID5 values only for show keys not already present.

**Output:** Show identity crosswalk with `show_id`, `show_key`, and `identity_method`.

### Part 1 — Stage 2: Generate source and look proxies

Create stable derived identifiers for traceability where the raw file has no source IDs.

**Actions:**

- derive `source_post_id` from a normalized `post_id` or `image_key`;
- derive a deterministic look/image proxy from `image_key` only when needed;
- label these fields as `derived_source_post_id` and `derived_look_id` in staging; and
- do not represent them as confirmed Vogue database IDs until cross-validated.

**Output:** Derived source-identity crosswalk.

### Part 1 — Stage 3: Generate controlled aggregation fields

Create fields that can be calculated from the image/color rows under an approved definition.

**Actions:**

- set `source_level = look` only under the approved image-to-look policy;
- calculate `occurrences` using the approved count definition;
- preserve the underlying row count and image count separately; and
- retain the raw values used for each aggregate.

**Output:** Aggregated runway-observation staging file.

### Part 1 — Stage 4: Resolve NBS fields by lookup

Populate NBS identifiers from the authoritative NBS reference rather than inventing them.

**Actions:**

- map the source `color_id` through the canonical NBS reference;
- populate `iscc_nbs_number`, `iscc_nbs_level1`, `iscc_nbs_level2`, and `iscc_nbs_level3` where a valid lookup exists;
- preserve unresolved mappings in an exception file; and
- record NBS mapping and reference versions.

**Output:** NBS-enriched staging file and unresolved-mapping queue.

### Part 1 — Stage 5: Assign controlled metadata

Populate fields that are processing metadata or approved controlled values.

**Actions:**

- assign ingestion `created_at` only as the processing timestamp;
- validate the source `run_id` against the `runs` table or create a controlled ingestion run later;
- populate `source = Vogue`;
- populate `collection_type` or `fashion_week` only when approved by metadata policy; and
- never use ingestion time as `show_date`.

**Output:** Metadata-completed staging file and exception report.

### Part 1 — Stage 6: Apply prominence policy

Resolve the missing `prominence_score` without overstating its authority.

**Actions:**

- recompute prominence from the original CV output when available; or
- calculate a clearly labeled proxy from available fields such as `proportion` only if approved;
- preserve `prominence_method` and `prominence_is_proxy`; and
- do not silently treat a proxy as the original prominence score.

**Output:** Prominence-enriched staging file or explicit unresolved-prominence queue.

### Part 1 — Stage 7: Produce the Part 2 handoff

Combine the approved derived fields, lookup fields, raw lineage, and exceptions into a controlled handoff file.

**Output:** SS2026 enriched Vogue handoff file for Part 2.

Part 1 does not insert into `shows`, `looks`, or `runway_color_presence`.

## 5. Part 2 — Show-Level Staging and Ingestion

### Part 2 — Stage 0: Source scope and manifest

Confirm the authoritative file, target subset, source lineage, and ingestion scope.

**Actions:**

- register the source filename and checksum;
- isolate `year = 2026` and the `Spring` season group;
- confirm 4,227 target rows and 19 distinct brands;
- preserve SS2024 and SS2025 rows outside the SS2026 load scope; and
- confirm that the target is intended for `shows`, not direct color-presence ingestion.

**Output:** SS2026 source manifest and scope freeze.

### Part 2 — Stage 1: Source profiling and grain validation

Confirm that the source can be reduced from image/color grain to show grain.

**Actions:**

- profile brand, season, year, `post_id`, and `image_key`;
- count distinct image/post identities by brand;
- identify duplicate color rows within an image;
- verify that 19 normalized brand groups exist; and
- generate a source-quality report for missing show-level fields.

**Output:** Source profile and grain-validation report.

### Part 2 — Stage 2: Normalize show metadata

Create normalized show-key fields without changing the source file.

**Actions:**

- normalize brand spelling and whitespace;
- set the database season value to `Spring`;
- set the database year to integer `2026`;
- create a stable `show_key = normalized_brand|Spring|2026`;
- retain the original brand and season values for audit; and
- preserve the source run ID and source filename.

**Output:** Normalized show-key staging file.

### Part 2 — Stage 3: Resolve show identity

Resolve each normalized show key against the existing `shows` table before generating new identifiers.

**Actions:**

- look up existing rows by normalized brand, season, and year;
- reuse an existing valid `show_id` when the identity matches;
- generate a deterministic UUID5 only when no matching row exists;
- use a stable namespace and the normalized show key as the UUID5 name; and
- never generate a new random show ID on every rerun.

**Output:** Show identity crosswalk containing `show_key`, `show_id`, identity status, and resolution method.

### Part 2 — Stage 4: Resolve required show attributes

Complete or explicitly classify show-level attributes needed by the `shows` schema.

**Actions:**

- resolve the actual show date for each brand from an approved Vogue/show source;
- resolve `show_url` or collection URL when available;
- confirm `fashion_week` and `collection_type` values;
- assign `source = Vogue` or the project’s approved source value;
- assign `ingested_run_id` from the controlled ingestion run; and
- place unresolved attributes into an exception file rather than inventing values.

**Important rule:** `created_at` is ingestion metadata. It must not be used as a substitute for `show_date`.

**Output:** Enriched show staging file plus unresolved-attribute exception file.

### Part 2 — Stage 5: Build the `shows` load file

Create the exact database load shape with one row per show.

**Expected columns:**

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

**Expected row count:** 19, subject to Stage 4 exceptions.

Color-level fields such as `color_id`, NBS levels, prominence, and occurrences do not belong in the `shows` load file. They remain in the separate `runway_color_presence` staging process.

**Output:** `shows` load-ready CSV and row-level validation report.

### Part 2 — Stage 6: Pre-ingestion validation

Validate the load file without writing to the database.

**Checks:**

- one row per `show_key`;
- no duplicate `show_id` values;
- UUID format is valid;
- `season = Spring` and `year = 2026`;
- `brand` is nonblank;
- `source` is populated;
- show-date policy is satisfied;
- existing `show_id` matches are not duplicated;
- `ingested_run_id` is a registered UUID; and
- no SS2024 or SS2025 row is included.

**Output:** Pre-ingestion pass/fail report and approval decision.

### Part 2 — Stage 7: Ingestion authorization

Confirm that all required metadata and exception decisions are approved.

**Actions:**

- review unresolved show dates and URLs;
- approve nullable fields explicitly;
- confirm deterministic ID policy;
- confirm ingestion run ID;
- confirm no destructive overwrite is planned; and
- authorize the controlled database load.

**Output:** Ingestion authorization record.

### Part 2 — Stage 8: Controlled ingestion to `shows`

Insert or upsert only the approved 19-row show-level load file.

**Actions:**

- create or use the approved ingestion run record;
- upsert by the governed show identity key;
- preserve existing valid show rows;
- reject duplicate or unresolved records according to the approval decision; and
- record inserted, updated, skipped, and rejected counts.

**Output:** Database ingestion report and final show crosswalk.

This stage is not authorized by this planning document and must be initiated separately.

## 6. Current readiness assessment

The source is suitable for beginning **Part 1 → Stage 0**. It is not ready for direct `shows` ingestion because the SS2026 rows lack show-level date and identity metadata.

The most important unresolved item is the actual show date for each of the 19 brands. It must be obtained from an approved source or explicitly accepted as nullable under the database policy. It must not be fabricated from the file creation date or the later database ingestion date.

Part 1 can generate deterministic identifiers, controlled aggregates, NBS lookups, and clearly labeled proxies. It cannot authoritatively reconstruct show dates, Vogue URLs, or original CV prominence when those values are absent.

## 7. Boundaries

- This process creates show-level records only.
- It does not ingest `runway_color_presence`.
- It does not populate `looks`.
- It does not resolve SS2026 NBS fields.
- It does not build `engineered_features`.
- It does not create predictions.
- It does not modify the database until Stage 8 is separately authorized.

## 8. Execution record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 1 — Raw File Completion and Derived Metadata
Stage: Stage 0 — Derivation policy freeze
Status: Planned; staging process documented
Next action: Confirm and execute Part 1 → Stage 0
```

## 9. Version history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | Created the SS2026 Vogue show-level staging and controlled-ingestion process. |
| 1.1 | 2026-12-04 | Added Part 1 for time-constrained raw-file completion and derived metadata before show-level staging. |
