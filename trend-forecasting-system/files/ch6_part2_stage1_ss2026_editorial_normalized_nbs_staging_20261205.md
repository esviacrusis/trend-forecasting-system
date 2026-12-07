# Chapter 6 → Part 2 → Stage 1 — SS2026 editorial normalization and NBS staging

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH REVIEW FINDINGS**  
Execution type: workbook transformation and read-only NBS lookup

Input: `/Users/eric/Downloads/editorial_ground_truth_ingest_till_2026_pantone_nbs_mapped.xlsx`  
Output: `/Users/eric/Documents/CSUEB Subjects/2026 Spring/BAN 693 Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch6_part2_stage1_ss2026_editorial_normalized_nbs_staging_20261205.csv`

## Staging result

- SS2026 rows staged: **183**
- Candidate positives: **66**
- Candidate negatives: **117**
- Article-reference rows: **66**
- NBS numbers mapped to `color_canonical`: **142**
- NBS numbers unresolved: **41**
- Positive rows with unresolved NBS: **10**
- Negative rows with unresolved NBS: **31**
- Database NBS reference: `NBS-SP-440`

## Transformations applied

- Restricted the workbook to `season=SS`, `year=2026`.
- Normalized season to `Spring` for database alignment.
- Preserved source color IDs separately from authoritative canonical color IDs.
- Mapped supplied `source_nbs_number` values to `color_canonical.iscc_nbs_number`.
- Preserved unresolved NBS rows with explicit `unresolved_nbs_number` status.
- Preserved candidate labels without approving them for database ingestion.
- Flagged all candidate negative rows for complete article review.

## Decision

The normalized staging file is ready for Stage 2 review. It is not an ingestion file yet: candidate labels, unresolved NBS rows, and negative coverage still require policy review and linkage to the SS2026 prediction feature IDs.

## Next action

Proceed to Chapter 6 → Part 2 → Stage 2 to apply the complete-article review and `editorial_label` 0/1/NULL governance rules.
