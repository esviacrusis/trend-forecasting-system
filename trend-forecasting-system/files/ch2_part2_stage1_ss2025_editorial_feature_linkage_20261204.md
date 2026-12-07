# Chapter 2 — Part 2 — Stage 1 Output

## SS2025 Editorial Feature Linkage

**Execution Structure:** Chapter 2 — SS2025 Editorial Ground Truth Revision  
**Part:** Part 2 — Editorial Coverage and Label Generation  
**Stage:** Stage 1 — Link article colors to the frozen feature run  
**Date:** 2026-12-04  
**Status:** COMPLETE WITH UNMATCHED CANDIDATES  
**Database writes:** None  
**Model training:** None

## 1. Linkage rule

Editorial NBS observations were matched to the frozen feature run using:

```text
color_id
season = Spring
year = 2025
run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

## 2. Linkage results

| Measure | Result |
|---|---:|
| Eligible editorial observations | 24 |
| Distinct editorial NBS colors | 21 |
| Feature rows in target run | 80 |
| Linked editorial feature colors | 5 |
| Unlinked editorial NBS colors | 16 |
| Distinct linked feature IDs | 5 |
| Duplicate linked feature IDs | 0 |
| Feature-run mismatches | 0 |

## 3. Linked colors

| NBS ID | Canonical name | Editorial terms |
|---:|---|---|
| 7 | Pale pink | Powder Pink |
| 60 | Light grayish brown | Caffè Mocha; Mocha Mousse; Taupe |
| 181 | Light blue | Cerulean |
| 263 | White | White |
| 265 | Medium gray | Shimmering Silver |

## 4. Unlinked colors

Sixteen valid editorial NBS colors do not have a matching feature row in the selected Vogue feature population. They are retained in:

```text
files/stage4output_editorial_ground_truth_unlinked_candidates_20261201.csv
```

This is a feature-population coverage limitation, not an NBS mapping failure. Unlinked colors cannot receive a final `feature_id`-based editorial label in the current destination design.

## 5. Stage boundary

Stage 1 did not:

- assign final editorial labels;
- convert unlinked colors into negatives;
- insert rows into `editorial_ground_truth`;
- modify `engineered_features`; or
- train a model.

## 6. Decision

Proceed to **Chapter 2 → Part 2 → Stage 2 — Generate governed `0/1/NULL` editorial labels** using the 5 linked feature colors and the approved three-article universe. Preserve the 16 unlinked colors as audit-only records.

## 7. Traceability

- Part 2 Stage 0: `files/ch2_part2_stage0_ss2025_editorial_article_universe_20261204.md`
- Prior linkage output: `files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv`
- Unlinked audit output: `files/stage4output_editorial_ground_truth_unlinked_candidates_20261201.csv`
- Feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-04

Stage 1 reclassified the existing SS2025 editorial linkage output under Chapter 2 Part 2. Five valid NBS colors linked to feature IDs; sixteen valid NBS colors remain unlinked for audit.
