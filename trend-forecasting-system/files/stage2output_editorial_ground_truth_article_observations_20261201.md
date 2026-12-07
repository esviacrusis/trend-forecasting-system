# Editorial Ground Truth Stage 2 Output — Normalized Article Observations

**Stage:** 2 — Article evidence normalization  
**Execution date:** 2026-12-01  
**Status:** COMPLETE  
**Database writes:** None

## 1. Input and scope

Input:

```text
files/stage1output_editorial_ground_truth_nbs_validation_20261201.csv
```

Only Stage 1 rows classified as `eligible_for_stage2` were normalized. The 12 Stage 1 review rows were carried forward separately and were not used as confirmed evidence.

## 2. Normalization results

| Measure | Result |
|---|---:|
| Eligible source rows normalized | 24 |
| Distinct source articles | 3 |
| Distinct canonical NBS colors | 21 |
| Duplicate normalized observations | 0 |
| NBS IDs unresolved | 0 |
| Review rows carried forward | 12 |
| Outcome window | 2025-01-01 through 2025-07-31 |
| Forecast cutoff | 2024-11-30 |
| Normalized season/year | Spring 2025 |

## 3. Normalized observation grain

Each normalized row represents one article/color observation:

```text
article URL + raw editorial color term + canonical NBS color ID
```

Stable identifiers were generated for:

- `article_id`, based on the source article URL;
- `article_observation_id`, based on article URL, raw color term, and canonical NBS ID.

The same article and NBS color may appear under different editorial terms. This is preserved intentionally for Stage 3 aggregation. For example, `Caffè Mocha` and `Mocha Mousse` both map to NBS ID 60 in the same Marie Claire article.

## 4. Output

Primary normalized observation file:

```text
files/stage2output_editorial_ground_truth_article_observations_20261201.csv
```

The output preserves:

- source article and publication;
- article date;
- raw editorial color term;
- canonical NBS ID and description;
- Pantone equivalent and supplied mapping status;
- article URL and reference URL;
- normalized Spring 2025 season/year;
- forecast cutoff and outcome window;
- source-file lineage.

Review carry-forward file:

```text
files/stage2output_editorial_ground_truth_scope_review_20261201.csv
```

This contains the 12 rows excluded from normalization because their publication dates were unverified or their source season was Fall/Winter 2025.

## 5. Stage 2 decision

**Proceed to Stage 3 — confirmed-positive aggregation.**

Stage 3 will aggregate the 24 normalized observations by canonical NBS color, season, and year, preserve supporting article references, and classify the evidence for confirmed-positive candidate generation.

No `editorial_label` values have been created and no database rows have been inserted.

## 6. Traceability

- Stage 0: `files/stage0output_editorial_ground_truth_scope_policy_20261201.md`
- Stage 1 report: `files/stage1output_editorial_ground_truth_source_profile_20261201.md`
- Stage 1 profile: `files/stage1output_editorial_ground_truth_nbs_validation_20261201.csv`
- Normalization script: `scripts/stage2_normalize_editorial_ground_truth.py`
- Final destination: `public.editorial_ground_truth`

### Revision notation — 2026-12-01 23:15 PST

Stage 2 normalized 24 eligible article/color observations, preserved 12 review rows, and retained duplicate editorial terms as separate evidence before aggregation. No data was changed in the database.
