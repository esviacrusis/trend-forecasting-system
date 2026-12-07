# Chapter 6 → Part 2 → Stage 0 — SS2026 editorial source and outcome-window freeze

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **COMPLETE WITH SOURCE LIMITATIONS**  
Execution type: read-only workbook profile and scope audit

## Approved source reference

`/Users/eric/Downloads/editorial_ground_truth_ingest_till_2026_pantone_nbs_mapped.xlsx`

Primary sheet: `Mapped Editorial Colors`  
Supporting sheet: `Methodology`

## Frozen outcome window

- Start: **2026-01-01**
- End: **2026-07-31**
- Target: `editorial_label`
- Evidence unit: editorial article coverage of the SS2026 color universe

## SS2026 source profile

| Measure | Result |
|---|---:|
| Workbook SS2026 rows | 183 |
| Distinct color IDs | 183 |
| Editorial label = 1 | 66 |
| Editorial label = 0 | 117 |
| Distinct article URLs | 22 |
| Distinct article dates | 20 |
| Earliest article date | 2026-01-01 |
| Latest article date | 2026-06-30 |
| Positive rows with article references | 66 |
| Positive rows with NBS number | 56 |
| Positive rows without NBS number | 10 |
| All rows without NBS number | 41 |

All identified article dates fall within the approved `2026-01-01` through `2026-07-31` outcome window.

## Source interpretation

- The workbook contains an aggregated color-level outcome file, not a normalized `editorial_articles` load file.
- The `editorial_label` values are candidate outcome labels supplied by the workbook and require the subsequent coverage and NBS policy checks.
- The 117 negative rows have blank article references in this workbook. They must not be treated as approved negatives until complete article-universe review confirms that the colors were absent from all approved articles.
- The workbook contains Pantone and NBS-related fields, but 10 positive rows and 41 total rows lack an NBS number. These rows require the approved unresolved-NBS policy before prediction linkage.
- The workbook methodology states that Pantone-to-NBS mapping is an approximate analytical mapping, not an official equivalency.

## Database reconciliation

The live `editorial_articles` table remains empty. This workbook can serve as the approved staging reference, but it must first be transformed into normalized article records or an auditable aggregated outcome staging file before database ingestion and prediction linkage.

## Decision

- SS2026 editorial source scope and outcome window are now frozen using the supplied workbook.
- No SS2026 editorial labels were inserted during this stage.
- No prediction rows were joined or changed.
- NBS normalization, negative-label approval, and feature linkage remain subsequent-stage activities.

## Next action

Proceed to **Chapter 6 → Part 2 → Stage 1** to normalize the workbook’s article/color evidence and apply the approved NBS mapping policy.
