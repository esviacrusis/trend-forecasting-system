# Chapter 2 — Part 1 — Stage 1 Output

## SS2025 Editorial Source and NBS Profile

**Execution Structure:** Chapter 2 — SS2025 Editorial Ground Truth Revision  
**Part:** Part 1 — Editorial Source and NBS Validation  
**Stage:** Stage 1 — Profile articles, dates, publications, and NBS mappings  
**Date:** 2026-12-04  
**Status:** COMPLETE WITH REVIEW ITEMS  
**Database writes:** None  
**Model training:** None

## 1. Source profile

| Measure | Result |
|---|---:|
| Populated source rows | 36 |
| Distinct editorial color terms | 36 |
| Distinct supplied NBS IDs | 29 |
| Rows with article URLs | 36 |
| Rows with Pantone evidence | 36 |
| Eligible verified SS2025 rows | 24 |
| Rows with unverified publication dates | 8 |
| Fall/Winter 2025 rows outside scope | 4 |

## 2. NBS validation

All 29 distinct supplied NBS IDs were found in the active 267-row `color_canonical` reference.

```text
36 of 36 source rows have valid NBS IDs
0 NBS IDs unresolved in the scoped source profile
```

The NBS description was consistent with the corresponding canonical NBS record for the IDs checked. Pantone descriptions remain supporting evidence and are not treated as canonical IDs.

## 3. Scope classification

| Classification | Rows | Treatment |
|---|---:|---|
| Eligible verified SS2025 | 24 | Continue to Stage 2 |
| Spring 2025 with unverified date | 8 | Retain for audit; do not use for current labels |
| Fall/Winter 2025 | 4 | Outside current SS2025 scope |

## 4. Mapping-status interpretation

The source contains descriptions such as supported, inferred, semantic match, broad category, and metallic-related mappings. These descriptions are preserved as evidence. A valid supplied NBS ID may continue to the next stage, but ambiguous or unsupported semantic claims must remain visible in the lineage.

## 5. Stage boundary

Stage 1 did not:

- create `editorial_label` values;
- convert unverified-date rows into positives or negatives;
- reinterpret Pantone names as canonical NBS values;
- modify the database;
- modify `engineered_features`; or
- train a model.

## 6. Decision

Proceed to **Chapter 2 → Part 1 → Stage 2 — Normalize article/color observations** using the 24 eligible verified SS2025 rows. Preserve the 12 review rows separately for audit.

## 7. Traceability

- Stage 0 scope freeze: `files/ch2_part1_stage0_ss2025_editorial_source_scope_20261204.md`
- Prior source profile: `files/stage1output_editorial_ground_truth_source_profile_20261201.md`
- Full NBS validation: `files/stage1output_editorial_ground_truth_nbs_validation_20261201.csv`
- Scope review: `files/stage1output_editorial_ground_truth_scope_review_20261201.csv`
- Canonical reference: `public.color_canonical`

### Revision notation — 2026-12-04

Stage 1 reused the prior SS2025 profile and NBS validation. The results were reclassified under Chapter 2 Part 1 without changing source data or database records.
