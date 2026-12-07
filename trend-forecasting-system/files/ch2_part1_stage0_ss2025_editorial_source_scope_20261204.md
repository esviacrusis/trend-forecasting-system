# Chapter 2 — Part 1 — Stage 0 Output

## SS2025 Editorial Source and Scope Freeze

**Execution Structure:** Chapter 2 — SS2025 Editorial Ground Truth Revision  
**Part:** Part 1 — Editorial Source and NBS Validation  
**Stage:** Stage 0 — Confirm SS2025 article source and outcome window  
**Date:** 2026-12-04  
**Status:** COMPLETE — scope freeze  
**Database writes:** None  
**Model training:** None

## 1. Approved source

The governing SS2025 editorial source is:

```text
Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx
```

The source contains 36 populated color-term rows. Earlier CSV artifacts remain preserved for audit history and are not combined with this workbook.

## 2. Frozen editorial scope

| Item | Approved value |
|---|---|
| Cohort | Spring/Summer 2025 |
| Normalized season | Spring |
| Verified eligible rows | 24 |
| Rows requiring review | 12 |
| Outcome window | 2025-01-01 through 2025-07-31 |
| Forecast cutoff | 2024-11-30 |
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Canonical color standard | ISCC-NBS, `NBS-SP-440`, 267 colors |

The 12 review rows are retained for audit and are not part of the current eligible SS2025 editorial observation set. They include unverified publication dates and out-of-scope Fall/Winter 2025 records.

## 3. Mapping scope

The editorial source includes Pantone evidence and supplied NBS equivalents. The NBS number must be validated against `color_canonical` before it can support a canonical editorial label.

Editorial terms remain source vocabulary. The authoritative join key is the validated NBS number and associated project `color_id`.

## 4. Outcome policy boundary

Editorial evidence is post-forecast outcome data:

```text
Vogue + social media + Google Trends → engineered_features = X
Editorial article evidence → editorial_label = Y-editorial
```

Editorial outcome fields must not be copied into the pre-forecast feature vector.

## 5. Stage boundary

Stage 0 does not:

- create editorial labels;
- resolve ambiguous NBS mappings;
- insert editorial rows into the database;
- modify `engineered_features`;
- rerun the proxy or editorial model; or
- combine editorial and retail outcomes.

## 6. Next action

Proceed to **Chapter 2 → Part 1 → Stage 1 — Profile articles, dates, publications, and NBS mappings**.

## 7. Traceability

- Earlier source profile: `files/stage1output_editorial_ground_truth_source_profile_20261201.md`
- Scope review: `files/stage1output_editorial_ground_truth_scope_review_20261201.csv`
- Article observations: `files/stage2output_editorial_ground_truth_article_observations_20261201.csv`
- Final staging specification: `docs/EDITORIAL_GROUND_TRUTH_FINAL_STAGING_AND_INGESTION_20261201.md`
- Chapter 2 execution structure: `docs/Execution Structure Chapter 2 SS2025 Editorial Ground Truth Revision Version 1.0 2026-12-04.md`

### Revision notation — 2026-12-04

Chapter 2 Part 1 Stage 0 formalizes the revised SS2025 editorial source and scope. Existing profiling outputs are reused; no source or database changes were performed.
