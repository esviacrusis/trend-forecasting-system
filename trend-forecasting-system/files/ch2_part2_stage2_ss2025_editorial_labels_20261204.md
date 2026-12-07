# Chapter 2 — Part 2 — Stage 2 Output

## SS2025 Governed Editorial Labels

**Date:** 2026-12-04  
**Status:** COMPLETE — CSV output only  
**Database writes:** None  
**Model training:** None

## Result

| Measure | Rows |
|---|---:|
| Vogue feature rows | 80 |
| `editorial_label = 1` | 5 |
| `editorial_label = 0` | 75 |
| `editorial_label = NULL` | 0 |
| Approved articles | 3 |
| Editorial outcome window | 2025-01-01 through 2025-07-31 |

## Policy applied

The three verified SS2025 articles are the complete approved editorial universe for this exercise. A color present in at least one approved article receives `1`; a color absent from all three receives `0`. The 16 valid editorial NBS colors that do not match the 80-row Vogue feature population remain audit-only and do not create feature rows.

## Output

`files/ch2_part2_stage2_ss2025_editorial_labels_20261204.csv`

The output preserves feature IDs, NBS identifiers, source lineage, mapping metadata, outcome windows, and the coverage policy version.

## Boundary confirmation

- No database rows were inserted or updated.
- `engineered_features` was not modified.
- No combined editorial/retail target was created.
- No model was trained.
- Retail labels remain separate.

## Next action

Proceed to **Chapter 2 → Part 2 → Stage 3 — Validate label timing, NBS linkage, and class balance**.
