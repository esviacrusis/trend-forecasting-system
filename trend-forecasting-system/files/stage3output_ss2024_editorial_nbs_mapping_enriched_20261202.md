# SS2024 Editorial Stage 3 — Enriched NBS Mapping

**Execution date:** 2026-12-02  
**Status:** Complete; redo using enriched workbook  
**Reference workbook:** `spring_2024_color_trends_pantone_references_nbs_enriched_20261202.xlsx`

## Results

| Status | Rows |
|---|---:|
| `mapped_source_supplied_single_nbs_candidate` | 2 |
| `ambiguous_source_supplied_nbs_family_candidates` | 35 |
| `unmapped_multiple_nbs_categories` | 1 |
| `unmapped_invalid_nbs_reference` | 0 |
| **Total** | **38** |

## Method

- The enriched workbook was used as the source of Pantone and NBS candidate values.
- Every workbook NBS number was checked against the live `color_canonical` table.
- Candidate names and numbers were preserved exactly as candidate sets.
- A source family such as Red, Blue, or Pink remains ambiguous because it maps to multiple NBS shades.
- No single shade was invented from the family label.

## Validation

- Active NBS records available in the database: 267.
- Invalid workbook NBS numbers: 0.
- Pantone references were preserved as evidence and were not used to override the workbook’s NBS candidate set.
- No editorial labels were created.
- No database changes were made.

## Decision

The enriched workbook is now the Stage 3 mapping reference. Stage 4 may aggregate only rows that are explicitly accepted as confirmed mappings; ambiguous family candidate rows and multiple-category rows must remain in the review audit.

Next stage: Stage 4 — aggregate confirmed SS2024 editorial positive candidates.
