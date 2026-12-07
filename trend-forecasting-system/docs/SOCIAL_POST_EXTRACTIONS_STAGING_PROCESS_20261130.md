# Instagram `social_post_extractions` Staging Process

## 1. Purpose

This document records the staging process used to transform the Instagram image color-extraction file into `public.social_post_extractions` records.

The process preserves Instagram identifiers, resolves parent posts, applies the authoritative 267-color ISCC-NBS reference, retains image-level observations, and records processing-run lineage. No substitute post IDs or NBS IDs are created.

## 2. Source and destination

Source file:

```text
/Users/eric/Downloads/Instagram_Images_Color_Ext_prominence_20261123_iscc_nbs (1).csv
```

Destination:

```text
public.social_post_extractions
```

The source is image/color-level data. Multiple rows may belong to the same post and image. The destination uses the current extraction key:

```text
post_id + extracted_at
```

Image-specific observations are preserved in `dominant_colors_lab` and `color_proportion` JSONB arrays. A future enhancement may add `image_key` to the relational key or create a normalized post-image-color child table.

## 3. NBS and lineage rules

NBS lookups use `public.iscc_nbs_reference`; canonical IDs use `public.color_canonical`.

Rules:

- Valid NBS numbers and canonical IDs are 1–267.
- `canonical_color_id = iscc_nbs_number`.
- `detected_color_ids[]` contains NBS-aligned canonical IDs.
- `nbs_mapping_version = nbs-only-reset-20261130`.
- `nbs_reference_version = NBS-SP-440`.
- Image-derived observations use `evidence_type = image`.
- The source label `image-prominence-20261123` is not a database UUID.

Stage 6 created the database run:

```text
72c9d718-e418-4e0e-bcf5-70a6a4986912
```

## 4. Staging stages

### Stage 0 — Confirm grain and schema

Confirm that `social_posts.post_id` is the parent key and Instagram maps to `platform_id = 2`. Add explicit NBS arrays and mapping metadata to `social_post_extractions` while preserving the existing extraction fields.

Because the source is image-level and the current table key is post-level, Stage 5 aggregates color rows by post and extraction run while retaining image details in JSONB.

### Stage 1 — Profile the source

Script:

```text
scripts/stage1_profile_instagram_extractions.py
```

Output:

```text
files/stage1output_instagram_extractions_profile_20261130.csv
```

Results:

- 68,031 source rows and 58 source columns.
- 5,441 unique posts and 16,215 unique images.
- 54 source color IDs.
- All rows were Instagram records with post IDs, image keys, timestamps, URLs, prominence, confidence, and NBS shade names.
- No duplicate `post_id + image_key + color_rank` rows.

### Stage 2 — Normalize

Script:

```text
scripts/stage2_normalize_instagram_extractions.py
```

Output:

```text
files/stage2output_instagram_extractions_normalized_20261130.csv
```

Logic:

- Remove the UTF-8 BOM from `run_id`.
- Trim text fields and standardize `platform` to `instagram`.
- Normalize timestamps, numeric values, and Boolean values.
- Preserve mixed-type source values such as `moderate`.
- Preserve the source color identifier as `source_color_id`.
- Add `post_image_key`, `color_observation_key`, and `normalization_status`.

Result: 68,031 rows, 5,441 posts, 16,215 images, and 68,031 unique color observations.

### Stage 3 — Resolve parent posts

Script:

```text
scripts/stage3_resolve_instagram_social_posts.py
```

Output:

```text
files/stage3output_instagram_extractions_post_resolution_20261130.csv
```

Logic:

1. Match exact `post_id` against Instagram records in `public.social_posts`.
2. Do not invent IDs when no match exists.
3. Mark unresolved records as `pending_official_social_posts`.
4. Set the Instagram platform candidate to `platform_id = 2`.

Results:

- 4,693 unique posts matched by exact ID.
- 748 unique posts remained pending.
- 61,442 rows matched.
- 6,589 rows remained pending.

### Stage 4 — Map to authoritative NBS

Script:

```text
scripts/stage4_map_instagram_nbs.py
```

Output:

```text
files/stage4output_instagram_extractions_nbs_mapped_20261130.csv
```

Mapping:

```text
iscc_nbs_shade_name
→ iscc_nbs_reference.official_name
→ iscc_nbs_number
→ color_canonical.color_id
```

Added fields include `canonical_color_id`, `iscc_nbs_number`, NBS Levels 1–3, mapping status, confidence, evidence type, mapping version, reference version, and mapping note.

Alias rule:

```text
Dark grayish yellow brown
→ Dark grayish yellowish brown
→ NBS number 81
```

Results:

- 68,031 rows mapped.
- 0 unresolved colors.
- 265 unique NBS colors observed.
- 661 source aliases normalized.
- `canonical_color_id = iscc_nbs_number` for every row.

### Stage 5 — Prepare load-ready records

Script:

```text
scripts/stage5_prepare_instagram_extractions.py
```

Output:

```text
files/stage5output_instagram_social_post_extractions_load_ready_20261130.csv
```

Aggregation grain:

```text
post_id + extraction run
```

Logic:

- Aggregate 68,031 image/color observations into 5,441 post-level records.
- Store image-level LAB, prominence, Delta E, and proportion observations in JSONB arrays.
- Store NBS IDs, terms, hierarchy, statuses, confidences, and evidence types in aligned arrays.
- Set `extracted_at = 2026-11-23T00:00:00+00:00`, based on the controlled source run label and file date.
- Leave `run_id` blank until Stage 6 creates the database run record.

These arrays must have matching positions and cardinality:

```text
detected_color_ids[]
iscc_nbs_numbers[]
normalized_color_terms[]
iscc_nbs_level1[]
iscc_nbs_level2[]
iscc_nbs_level3[]
color_mapping_statuses[]
color_mapping_confidences[]
evidence_types[]
```

### Stage 6 — Load resolved records

Only records whose `post_id` exists in `social_posts` are loaded. Pending parent records remain in Stage 5 for retry.

Actions:

1. Create a `runs` record.
2. Copy Stage 5 into a temporary staging table.
3. Cast PostgreSQL-style arrays and JSON strings to database types.
4. Insert parent-resolved records.
5. Assign the database run UUID.

Results:

- 4,693 rows inserted into `public.social_post_extractions`.
- 4,693 distinct posts.
- 61,442 source color observations preserved.
- 0 orphan parent records.

### Stage 7 — Validate

Checks performed:

- Loaded row count equals 4,693.
- Distinct post count equals 4,693.
- No orphan `social_posts` parents.
- No duplicate `post_id + extracted_at` keys.
- No NBS values outside 1–267.
- No NBS array cardinality or positional alignment errors.
- Mapping and reference versions are correct.
- No loaded record lacks `run_id`.
- The processing run exists.
- JSONB observation count equals 61,442.

All Stage 7 checks passed.

## 5. Deferred records and retry procedure

There are 748 post-level records whose parents are not currently present in `social_posts`.

After official Instagram posts are ingested:

1. Re-run exact `post_id` matching.
2. Confirm the pending posts resolve.
3. Reuse the Stage 5 NBS mappings.
4. Create an explicitly identified retry run.
5. Load only newly resolved extraction records.
6. Re-run all Stage 7 checks.

Do not create substitute IDs or alter source `post_id` values.

## 6. Downstream dependency

```text
social_posts
    + social_post_extractions
    + social_post_metrics
        ↓
platform_color_signal
        ↓
engineered_features
        ↓
model_predictions
```

The current `build_platform_color_signal.py` uses `social_posts` and `social_post_extractions`. It should be enhanced to join `social_post_metrics` before production signal aggregation so engagement metrics are included.

## 7. Reproducibility

Scripts used:

```text
scripts/stage1_profile_instagram_extractions.py
scripts/stage2_normalize_instagram_extractions.py
scripts/stage3_resolve_instagram_social_posts.py
scripts/stage4_map_instagram_nbs.py
scripts/stage5_prepare_instagram_extractions.py
```

Controlled values:

```text
nbs_mapping_version = nbs-only-reset-20261130
nbs_reference_version = NBS-SP-440
evidence_type = image
platform_id = 2
```
