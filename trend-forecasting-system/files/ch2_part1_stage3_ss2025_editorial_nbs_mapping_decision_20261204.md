# Chapter 2 — Part 1 — Stage 3 Output

## SS2025 Editorial NBS Mapping Decision

**Execution Structure:** Chapter 2 — SS2025 Editorial Ground Truth Revision  
**Part:** Part 1 — Editorial Source and NBS Validation  
**Stage:** Stage 3 — Resolve or preserve ambiguous NBS mappings  
**Date:** 2026-12-04  
**Status:** COMPLETE — mappings validated and source evidence preserved  
**Database writes:** None  
**Model training:** None

## 1. Mapping results

| Measure | Result |
|---|---:|
| Eligible observations reviewed | 24 |
| Distinct observed NBS colors | 21 |
| Valid NBS IDs | 24 of 24 |
| Unresolved NBS IDs | 0 |
| Invalid NBS IDs | 0 |
| Editorial labels assigned | 0 |

All eligible observations map to the active 267-record `color_canonical` NBS reference.

## 2. Mapping policy

- The supplied NBS number is retained only when it exists in `color_canonical`.
- Pantone codes and editorial terms remain source evidence.
- Semantic, inferred, broad-category, and metallic-related descriptions remain visible in the mapping metadata.
- No Pantone name is treated as an exact NBS identity without a supplied valid NBS number.
- No additional NBS number was invented or forced during this stage.

## 3. Mapping output

The normalized observation file remains the authoritative Stage 3 input/output for the eligible observations:

```text
files/stage2output_editorial_ground_truth_article_observations_20261201.csv
```

The file preserves the raw term, normalized term, canonical NBS ID/name, Pantone evidence, mapping status, and source URLs.

## 4. Editorial-label boundary

Valid NBS mapping does not itself create an editorial label. Labels remain deferred until the article-coverage and feature-linkage stages.

```text
valid NBS mapping ≠ editorial_label = 1
```

The mapping is required for a valid downstream join; article evidence and approved coverage determine the label.

## 5. Stage decision

Chapter 2 Part 1 is complete for the current eligible SS2025 source. Proceed to **Chapter 2 → Part 2 → Stage 0 — Confirm the complete approved article universe**.

## 6. Boundary confirmation

- No NBS records were added or changed.
- No editorial labels were assigned.
- No database rows were inserted or updated.
- `engineered_features` was not modified.
- No model was trained.

## 7. Traceability

- Part 1 Stage 0: `files/ch2_part1_stage0_ss2025_editorial_source_scope_20261204.md`
- Part 1 Stage 1: `files/ch2_part1_stage1_ss2025_editorial_source_nbs_profile_20261204.md`
- Part 1 Stage 2: `files/ch2_part1_stage2_ss2025_editorial_observations_20261204.md`
- Normalized observations: `files/stage2output_editorial_ground_truth_article_observations_20261201.csv`
- NBS reference: `public.color_canonical`, `NBS-SP-440`

### Revision notation — 2026-12-04

Stage 3 confirmed that all eligible SS2025 editorial observations have valid NBS IDs. Existing source mapping descriptions were preserved; no forced remapping was performed.
