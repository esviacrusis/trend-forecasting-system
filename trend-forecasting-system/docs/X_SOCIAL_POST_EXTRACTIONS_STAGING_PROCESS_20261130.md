# X/Twitter `social_post_extractions` Staging Process

## 1. Purpose

This document records the staging process used to transform the X/Twitter image color-extraction file into `public.social_post_extractions` records.

The process preserves X post and image identifiers, resolves parent posts, applies the authoritative 267-color ISCC-NBS reference, retains image-level observations, and records processing-run lineage.

## 2. Source and destination

Source file:

```text
/Users/eric/Downloads/X_Images_Color_Ext_prominence_20261123_iscc_nbs.csv
```

Destination:

```text
public.social_post_extractions
```

The source is image/color-level data. Multiple rows may belong to the same X post and image. The destination extraction key is:

```text
post_id + extracted_at
```

Image-level observations are preserved in `dominant_colors_lab` and `color_proportion` JSONB arrays.

## 3. Platform and NBS rules

The source uses `platform = x`. The database reference uses:

```text
platform_name = twitter
platform_id = 1
```

The source `post_id` is preserved as the parent key for `social_posts`. No replacement IDs are created.

NBS rules:

- Valid NBS numbers and canonical IDs are 1–267.
- `canonical_color_id = iscc_nbs_number`.
- `detected_color_ids[]` contains NBS-aligned canonical IDs.
- `nbs_mapping_version = nbs-only-reset-20261130`.
- `nbs_reference_version = NBS-SP-440`.
- Evidence type is `image`.

The source label `image-prominence-20261123` is not a database UUID.

Stage 6 created the X/Twitter database run:

```text
131cf058-ef78-43ec-8571-9e8b2ec678b0
```

## 4. Staging stages

### Stage 0 — Confirm grain and platform mapping

Output:

```text
files/stage0output_x_social_post_extractions_grain_and_platform_check_20261130.csv
```

Decisions:

- Use `platform_id = 1`.
- Preserve X `post_id` as `social_posts.post_id`.
- Normalize `tweet_url` to the common `post_url` audit field.
- Preserve `author_username` as the common account-handle field.
- Preserve source `color_id` as `source_color_id`.
- Use post-level extraction records with image detail in JSONB.
- Create a new database processing run for the X batch.

### Stage 1 — Profile the source

Script:

```text
scripts/stage1_profile_x_extractions.py
```

Output:

```text
files/stage1output_x_extractions_profile_20261130.csv
```

Results:

- 69,273 source rows.
- 57 source columns.
- 14,583 unique posts.
- 15,777 unique images.
- 55 source color IDs.
- 0 duplicate `post_id + image_key + color_rank` rows.
- All rows use source platform `x`.
- All rows contain required post IDs, image keys, timestamps, URLs, prominence, confidence, and NBS names.
- All rows have NBS status `Mapped`.
- Date range: August 1, 2024 through November 30, 2025.

### Stage 2 — Normalize source fields

Script:

```text
scripts/stage2_normalize_x_extractions.py
```

Output:

```text
files/stage2output_x_extractions_normalized_20261130.csv
```

Transformations:

- Remove the UTF-8 BOM from `run_id`.
- Trim text fields.
- Normalize timestamps, numeric fields, and Booleans.
- Preserve mixed-type source values such as `moderate`.
- Preserve source color IDs as `source_color_id`.
- Convert `tweet_url` to common `post_url`.
- Convert `author_username` to common `account_handle`.
- Add `post_image_key`.
- Add `color_observation_key`.
- Add `normalization_status = normalized`.

Results:

- 69,273 rows preserved.
- 63 normalized columns.
- 14,583 unique posts.
- 15,777 unique images.
- 69,273 unique color observations.

### Stage 3 — Resolve parent posts

Script:

```text
scripts/stage3_resolve_x_social_posts.py
```

Output:

```text
files/stage3output_x_extractions_post_resolution_20261130.csv
```

Resolution logic:

1. Match exact X `post_id` against Twitter records in `public.social_posts`.
2. Set `platform_id_candidate = 1`.
3. Preserve exact matches.
4. Mark any unmatched records as `pending_official_social_posts`.
5. Do not create replacement IDs.

Results:

- 69,273 rows matched by exact `post_id`.
- 14,583 unique posts resolved.
- 0 pending parent posts.
- 0 blank `social_post_id` values.

### Stage 4 — Map colors to authoritative NBS

Script:

```text
scripts/stage4_map_x_nbs.py
```

Output:

```text
files/stage4output_x_extractions_nbs_mapped_20261130.csv
```

Mapping logic:

```text
iscc_nbs_shade_name
→ iscc_nbs_reference.official_name
→ iscc_nbs_number
→ color_canonical.color_id
```

The standard alias correction is applied when required:

```text
Dark grayish yellow brown
→ Dark grayish yellowish brown
→ NBS number 81
```

Results:

- 69,273 rows mapped.
- 0 unresolved colors.
- All 267 NBS colors were observed.
- 598 source aliases normalized.
- `canonical_color_id = iscc_nbs_number` for every row.
- All rows use `evidence_type = image`.

### Stage 5 — Prepare load-ready records

Script:

```text
scripts/stage5_prepare_x_extractions.py
```

Output:

```text
files/stage5output_x_social_post_extractions_load_ready_20261130.csv
```

Aggregation grain:

```text
post_id + extraction run
```

Transformations:

- Aggregate 69,273 image/color observations into 14,583 post-level records.
- Preserve image-level LAB, prominence, Delta E, and proportion observations in JSONB arrays.
- Store NBS IDs, names, hierarchy, status, confidence, and evidence fields in aligned arrays.
- Set `extracted_at = 2026-11-23T00:00:00+00:00` based on the source run label and file date.
- Leave `run_id` blank until Stage 6 creates the database run.

The following arrays must have matching positions and cardinality:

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

Results:

- 14,583 post-level records.
- 69,273 source observations preserved.
- 15,777 source images represented.
- All parent posts resolved.

### Stage 6 — Load X/Twitter records

Actions:

1. Create an X-specific `runs` record.
2. Copy Stage 5 into a temporary staging table.
3. Cast PostgreSQL-style arrays and JSON strings to database types.
4. Insert records whose parent post exists.
5. Assign the X/Twitter processing run UUID.

Results:

- 14,583 rows inserted into `public.social_post_extractions`.
- 14,583 distinct X/Twitter posts.
- 69,273 source observations preserved.
- 0 orphan parent records.

### Stage 7 — Validate the load

Validation checks:

- Loaded row count equals 14,583.
- Distinct post count equals 14,583.
- Every parent belongs to Twitter `platform_id = 1`.
- No duplicate `post_id + extracted_at` keys.
- No orphan `social_posts` parents.
- No NBS values outside 1–267.
- No NBS array cardinality or positional alignment errors.
- Mapping and reference versions are correct.
- All records have valid run lineage.
- The processing run exists.
- JSONB observation count equals 69,273.

All Stage 7 checks passed.

## 5. Downstream dependency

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

The current `build_platform_color_signal.py` uses `social_posts` and `social_post_extractions`. It should join `social_post_metrics` before production aggregation so engagement metrics are included.

## 6. Reproducibility

Scripts used:

```text
scripts/stage1_profile_x_extractions.py
scripts/stage2_normalize_x_extractions.py
scripts/stage3_resolve_x_social_posts.py
scripts/stage4_map_x_nbs.py
scripts/stage5_prepare_x_extractions.py
```

Controlled values:

```text
platform_id = 1
nbs_mapping_version = nbs-only-reset-20261130
nbs_reference_version = NBS-SP-440
evidence_type = image
```
