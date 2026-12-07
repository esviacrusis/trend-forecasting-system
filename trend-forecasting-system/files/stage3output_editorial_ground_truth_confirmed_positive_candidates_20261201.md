# Editorial Ground Truth Stage 3 Output — Confirmed Positive Candidates

**Stage:** 3 — Confirmed-positive aggregation  
**Execution date:** 2026-12-01  
**Status:** COMPLETE  
**Database writes:** None

## 1. Aggregation grain

The 24 Stage 2 article/color observations were aggregated by:

```text
canonical color_id + season + year
```

Supporting article URLs, publication names, raw editorial terms, article dates, and observation counts were retained in the aggregate output.

## 2. Aggregation results

| Measure | Result |
|---|---:|
| Input observations | 24 |
| Confirmed-positive candidate colors | 21 |
| Candidate labels | 21 rows with `editorial_label_candidate = 1` |
| Candidate observation total | 24 |
| Season/year | Spring 2025 |
| Outcome window | 2025-01-01 through 2025-07-31 |
| Review rows | 12 |
| Unresolved NBS IDs | 0 |

All 21 aggregated colors have validated NBS IDs and eligible article evidence. They are confirmed-positive candidates, not yet final `editorial_ground_truth` rows.

## 3. Multiple-term aggregation

Some distinct editorial terms map to the same canonical NBS color. This evidence was aggregated rather than treated as duplicate loss:

| NBS ID | Canonical NBS name | Terms aggregated | Observations |
|---:|---|---|---:|
| 60 | Light grayish brown | Caffè Mocha; Mocha Mousse; Taupe | 3 |
| 177 | Brilliant blue | Azure; Sky Blue | 2 |

## 4. Outputs

Confirmed-positive candidates:

```text
files/stage3output_editorial_ground_truth_confirmed_positive_candidates_20261201.csv
```

Insufficient/unmatched review carry-forward:

```text
files/stage3output_editorial_ground_truth_insufficient_unmatched_20261201.csv
```

The review output contains the 12 rows isolated in Stage 1:

- 8 with unverified publication dates;
- 4 Fall/Winter 2025 rows outside SS2025 scope.

## 5. Label interpretation

The field `editorial_label_candidate = 1` is a staging candidate indicator. It is not yet inserted into `public.editorial_ground_truth`.

Final ingestion will occur only after each candidate is linked to one valid `feature_id` in engineered-feature run:

```text
bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

No negative labels were generated.

## 6. Stage 3 decision

**Proceed to Stage 4 — link confirmed-positive candidates to engineered features.**

Stage 4 will match the 21 candidate colors to Spring 2025 engineered-feature rows, preserve unmatched candidates for audit, and produce the final load-preparation input.

## 7. Traceability

- Stage 0: `files/stage0output_editorial_ground_truth_scope_policy_20261201.md`
- Stage 1: `files/stage1output_editorial_ground_truth_source_profile_20261201.md`
- Stage 2: `files/stage2output_editorial_ground_truth_article_observations_20261201.csv`
- Aggregation script: `scripts/stage3_aggregate_editorial_ground_truth.py`
- Final destination: `public.editorial_ground_truth`

### Revision notation — 2026-12-01 23:30 PST

Stage 3 aggregated 24 eligible article observations into 21 canonical NBS confirmed-positive candidates and preserved 12 review rows. No labels were inserted into the database.
