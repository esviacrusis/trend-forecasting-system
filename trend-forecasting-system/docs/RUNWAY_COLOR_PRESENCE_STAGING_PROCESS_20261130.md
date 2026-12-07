# Vogue `runway_color_presence` Staging Process

## 1. Purpose

This document preserves the staging and loading process used to transform the official Vogue image color-prominence file into `public.runway_color_presence`.

The process resolves Vogue source records to database shows and looks, applies the authoritative 267-color ISCC-NBS reference, preserves the official `shows` and `looks` records, and loads only destination-valid runway color presence records.

## 2. Source and destination

### Source file

```text
/Users/eric/Downloads/Vogue_Images_Color_Ext_prominence_20261123_iscc_nbs (1).csv
```

Source profile:

- 11,434 rows.
- 55 source columns.
- Image/color-level Vogue observations.
- Prominence and occurrence values.
- Vogue brand, season, year, post, and image identifiers.
- Source NBS shade names and mapping fields.

### Destination table

```text
public.runway_color_presence
```

The database load columns are:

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

The destination uniqueness rule is:

```text
show_id + look_id + color_id + run_id
```

Therefore, source duplicates at that grain must be aggregated before insertion.

## 3. Reference and lineage rules

### Show and look lineage

The official Vogue batch uses:

```text
run_id = 27746bbf-d320-4308-b825-c5756a7a1f06
```

This run is the manual Vogue ingestion record in `public.runs`.

### NBS reference

NBS lookups use:

```text
public.iscc_nbs_reference
```

The canonical color dimension uses:

```text
public.color_canonical
```

Controlled rules:

- NBS numbers 1–267 are the authoritative color identifiers.
- `color_id = iscc_nbs_number` after the NBS-only reset.
- `color_nbs_crosswalk` maps every NBS number to the same canonical ID.
- NBS mapping version: `nbs-only-reset-20261130`.
- NBS reference version: `NBS-SP-440`.

Seven NBS colors use documented parent-centroid fallbacks because their Level 3 centroid values were missing: 49, 66, 124, 142, 161, 167, and 170.

## 4. Staging stages

### Stage 0 — Define the target grain

Confirm that each destination record represents one color observation for one look within one show and ingestion run:

```text
show_id + look_id + color_id + run_id
```

Required relationships:

```text
runway_color_presence.show_id → shows.show_id
runway_color_presence.look_id → looks.look_id
runway_color_presence.color_id → color_canonical.color_id
runway_color_presence.run_id → runs.run_id
```

### Stage 1 — Profile the Vogue source

Profile the source row count, field count, missing identifiers, source NBS status, and duplicate destination keys.

Baseline:

- 11,434 source rows.
- 55 source columns.
- Image/color-level records.
- Source rows may repeat the same destination show/look/color/run key.

### Stage 2 — Normalize source fields

Output family:

```text
files/stage2output_runway_color_presence_normalized_20261123.csv
```

Normalization includes:

- standardizing platform, season, and year fields;
- preserving source post and image identifiers;
- preserving prominence and proportion measurements;
- normalizing timestamps and numeric fields;
- retaining the original source color name and NBS name;
- preserving source lineage fields for audit.

The original source color identifier is retained as source metadata and is not assumed to be the final database `color_id`.

### Stage 3 — Resolve shows and looks

Output:

```text
files/stage3output_runway_color_presence_show_look_resolution_20261123.csv
```

Show resolution derives the Vogue show relationship from brand, season, and year. Look resolution uses the Vogue source post/image identity and the populated `looks` table.

Results:

- 53 shows available in `public.shows`.
- 2,908 official Vogue looks available in `public.looks`.
- Official shows and looks were preserved during the color-dimension reset.
- The batch uses the manual ingestion run UUID listed above.

No show or look UUID is generated from a color observation. Parent identifiers must come from the existing relational tables.

### Stage 4 — Map source colors to NBS

Output family:

```text
files/stage4output_runway_color_presence_nbs_mapping_20261123.csv
files/stage4output_runway_color_presence_nbs_authoritative_20261123.csv
```

Mapping logic:

```text
source NBS shade name
→ iscc_nbs_reference official name
→ iscc_nbs_number
→ color_canonical.color_id
```

Alias rule applied:

```text
Dark grayish yellow brown
→ Dark grayish yellowish brown
→ NBS number 81
```

There were 117 source alias rows for this normalization. All source color observations were resolved to an NBS number after the alias correction.

### Stage 5 — Produce the authoritative load file

Authoritative rich staging output:

```text
files/stage5output_runway_color_presence_nbs_authoritative_alias_resolved.csv
```

Database-load-ready output:

```text
files/stage5output_runway_color_presence_nbs_only_deduplicated_20261130.csv
```

The load-ready file contains the exact destination columns and uses:

```text
color_id = iscc_nbs_number
```

Duplicate policy:

- Source rows are grouped by `show_id`, `look_id`, `color_id`, and `run_id`.
- `presence_id`: one retained UUID per grouped key.
- `prominence_score`: maximum source prominence retained.
- `occurrences`: summed across duplicate source rows.
- `source_level`: retained from the grouped records.

Results:

- 11,434 source rows.
- 410 duplicate destination keys.
- 428 duplicate rows collapsed.
- 11,006 unique load-ready rows.
- 255 unique NBS colors observed.
- No null `color_id` or NBS number.

### Stage 6 — Reset and rebuild the NBS color dimension

Before the reset, backups were created for the current synthetic color-dependent tables, including:

```text
backup_reset_20261130_color_canonical
backup_reset_20261130_color_lexicon
backup_reset_20261130_color_hierarchy
backup_reset_20261130_color_lab_mapping_rules
backup_reset_20261130_runway_color_presence
backup_reset_20261130_garment_colors
backup_reset_20261130_platform_color_signal
backup_reset_20261130_trends_signal
backup_reset_20261130_engineered_features
backup_reset_20261130_model_predictions
backup_reset_20261130_social_post_extractions
```

The reset rebuilt:

- 267 `color_canonical` records.
- Canonical IDs 1–267 aligned to NBS numbers 1–267.
- 267 `color_nbs_crosswalk` records.
- NBS metadata and controlled mapping versions.

Official `shows` and `looks` records were preserved.

### Stage 7 — Load `runway_color_presence`

The deduplicated official Vogue file was loaded into `public.runway_color_presence`.

Load results:

- 11,006 rows inserted.
- All show IDs resolve to `shows`.
- All look IDs resolve to `looks`.
- All color IDs resolve to the NBS-only `color_canonical` dimension.
- All records use the manual Vogue ingestion run.

## 5. Validation checks

Completed checks:

- `color_canonical` contains 267 records.
- `iscc_nbs_reference` contains 267 records.
- `color_nbs_crosswalk` contains 267 mapped records.
- Canonical `color_id` equals `iscc_nbs_number` for all 267 colors.
- `runway_color_presence` contains 11,006 records.
- No null show, look, color, NBS, or run IDs.
- No duplicate `show_id + look_id + color_id + run_id` keys.
- `shows` contains 53 records.
- `looks` contains 2,908 records.
- Synthetic color-dependent records were cleared after backup.

## 6. Reproducibility and downstream use

The authoritative pipeline is:

```text
Vogue source CSV
    ↓
Stage 2 normalization
    ↓
Stage 3 show/look resolution
    ↓
Stage 4 NBS mapping
    ↓
Stage 5 duplicate aggregation and load-ready file
    ↓
NBS-only color dimension reset
    ↓
runway_color_presence
    ↓
engineered_features
```

The original 11,434-row source remains the audit source. The database contains 11,006 rows because the destination uniqueness rule requires duplicate source observations to be aggregated.
