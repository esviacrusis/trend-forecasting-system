# SS2024 Social Color-Extraction Staging Plan

**Document date:** 2026-12-02  
**Scope:** Social posts dated August 1–November 30, 2023 for SS2024  
**Status:** Staging plan for confirmation; no extraction or database writes performed

## 1. Purpose

This plan fills the confirmed SS2024 gap in `social_post_extractions`. The source posts already exist in `social_posts`, but no color-extraction records are linked to posts from the August–November 2023 pre-forecast window.

The process will use the existing NBS-only extraction and mapping methodology used for the later social data while creating a new, traceable extraction run.

## 2. Frozen scope

```text
Source table: social_posts
Post window: 2023-08-01 through 2023-11-30 inclusive
Expected source rows: 16,885
Target table: social_post_extractions
Canonical color standard: ISCC-NBS
Feature season: Spring 2024
Feature year: 2024
```

The post window is the pre-forecast input window for SS2024. It must not include the 2024 outcome period.

## 3. Required output fields

Each extracted post should preserve the existing table structure, including:

```text
post_id
extracted_at
detected_color_terms
detected_color_ids
sentiment_score
fashion_context_score
dominant_colors_lab
color_proportion
original_color_terms
normalized_color_terms
iscc_nbs_numbers
iscc_nbs_level1
iscc_nbs_level2
iscc_nbs_level3
color_mapping_statuses
color_mapping_confidences
evidence_types
nbs_mapping_version
nbs_reference_version
run_id
```

No extraction result should be inserted without the new extraction `run_id`.

## 4. Staging stages

### Stage 0 — Scope and source freeze

Actions:

- select posts from August 1–November 30, 2023;
- confirm the expected 16,885 source rows;
- confirm platform distribution and duplicate `post_id` status;
- create a new extraction run record; and
- freeze the source post list for this run.

Expected outputs:

```text
stage0output_ss2024_social_extraction_scope_20261202.md
stage0output_ss2024_social_extraction_source_manifest_20261202.csv
```

Confirmation gate: approve the source row count and extraction run scope.

### Stage 1 — Source-text and media readiness

Actions:

- check `text_content` availability;
- check media URL availability;
- identify posts with text only, image only, both, or neither;
- confirm language and post-type handling; and
- retain posts with no extractable color evidence as audit rows rather than silently dropping them.

Expected outputs:

```text
stage1output_ss2024_social_extraction_readiness_20261202.csv
stage1output_ss2024_social_extraction_readiness_20261202.md
```

Confirmation gate: approve the text/image extraction scope.

### Stage 2 — Text color-term extraction

Actions:

- extract raw color terms from `text_content`;
- preserve original terms exactly;
- normalize spelling, case, punctuation, and common variants;
- retain normalized-to-original term lineage; and
- avoid treating non-color fashion words as colors.

Expected outputs:

```text
stage2output_ss2024_social_text_color_terms_20261202.csv
stage2output_ss2024_social_text_color_terms_20261202.md
```

Confirmation gate: review term counts, empty-text rows, and false-positive candidates.

### Stage 3 — Image-color extraction

Actions:

- process available media where permitted;
- calculate dominant colors and proportions;
- preserve LAB or equivalent perceptual coordinates;
- record image-processing failures; and
- keep text and image evidence types separate.

Expected outputs:

```text
stage3output_ss2024_social_image_colors_20261202.csv
stage3output_ss2024_social_image_colors_20261202.md
```

Confirmation gate: review image-processing coverage and failure rates.

### Stage 4 — NBS mapping and validation

Actions:

- map normalized text terms to the NBS-only color reference;
- map image colors to NBS using the approved perceptual method;
- populate NBS levels 1, 2, and 3;
- assign mapping status and confidence;
- preserve unresolved terms as `unmapped` or `ambiguous`; and
- record the NBS mapping and reference versions.

Expected outputs:

```text
stage4output_ss2024_social_extractions_nbs_mapped_20261202.csv
stage4output_ss2024_social_extractions_nbs_mapped_20261202.md
```

Confirmation gate: verify NBS IDs, mapping statuses, and unresolved-color counts.

### Stage 5 — Social extraction consolidation

Actions:

- combine text and image extraction results by `post_id`;
- preserve distinct evidence types;
- deduplicate by `post_id` and extraction run;
- validate array lengths and NBS field alignment;
- ensure every result has the new run ID; and
- calculate source-to-extraction coverage.

Expected outputs:

```text
stage5output_ss2024_social_post_extractions_20261202.csv
stage5output_ss2024_social_post_extractions_20261202.md
```

Confirmation gate: approve the final row count, unique post count, and mapping coverage.

### Stage 6 — Controlled database ingestion

Actions:

- validate the staged file against the target table schema;
- insert using the new extraction run ID;
- use an idempotent key such as `post_id + run_id`;
- verify inserted row counts;
- verify all inserted post IDs exist in `social_posts`; and
- preserve the run completion record.

Expected output:

```text
stage6output_ss2024_social_extractions_ingestion_20261202.md
```

Confirmation gate: approve the staged file before database ingestion.

## 5. Coverage metrics

The process must report at least:

```text
source_posts
posts_with_text
posts_with_media
posts_with_text_or_media
posts_without_extractable_content
text_terms_extracted
image_colors_extracted
posts_with_any_color_evidence
posts_with_nbs_mapping
posts_unmapped
posts_ambiguous
unique_nbs_colors
database_rows_inserted
```

Coverage must be measured against the frozen 16,885-post source manifest, not only against successfully processed rows.

## 6. Rules and limitations

- Use the ISCC-NBS standard only for canonical color output.
- Do not assign a color ID merely because a post has no extracted color.
- Do not convert unmapped or ambiguous colors into negative social signals.
- Do not mix SS2024 and SS2025 extraction runs.
- Do not overwrite the existing SS2025 extraction records.
- Keep source posts without color evidence for coverage reporting.
- A missing extraction is different from an extracted post with no detected color.

## 7. Recommended execution order

Proceed one stage at a time:

```text
Stage 0 → Stage 1 → Stage 2 → Stage 3 → Stage 4 → Stage 5 → Stage 6
```

The first action is Stage 0 source freeze and manifest creation. No extraction should begin until the 16,885-row scope is confirmed.

## 8. Traceability

- SS2024 source inventory: `files/stage0output_ss2024_source_coverage_inventory_20261202.md`
- Social gap diagnostic: `files/stage0output_ss2024_social_extraction_gap_20261202.md`
- Existing Instagram staging methodology: `docs/SOCIAL_POST_EXTRACTIONS_STAGING_PROCESS_20261130.md`
- Target table: `social_post_extractions`
- Source table: `social_posts`
