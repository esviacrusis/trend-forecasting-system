# Retail Part 2 Stage 1 Output — Validated Source Profile

**Stage:** 1 — Profile the validated retail package  
**Execution date:** 2026-12-02  
**Status:** COMPLETE WITH RECONCILIATION FLAG  
**Database writes:** None

## 1. Source reviewed

Primary Part 2 input:

```text
files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv
```

This is the previously produced publish-ready NBS aggregate output. It was profiled as the current authoritative Part 2 input candidate.

## 2. Profile results

| Measure | Result |
|---|---:|
| Aggregate rows | 136 |
| Distinct NBS IDs | 136 |
| NBS IDs matched to `color_canonical` | 136 |
| NBS IDs unresolved | 0 |
| Observation period | 2025-01-01 through 2025-07-31 |
| Season/year | SS 2025, normalized to Spring 2025 |
| Retail observation total | 83,728 |
| Retailers represented in row-level source | 5 |
| Rows with `retail_product_count` populated | 0 |
| Rows with `retail_product_count` missing | 136 |

## 3. NBS and temporal validation

All 136 aggregate rows are marked as validated Pantone-assisted single-candidate NBS mappings and matched the live 267-row `color_canonical` reference.

All rows have the approved outcome period:

```text
2025-01-01 through 2025-07-31
```

The source season is `SS`; Part 2 normalizes this to `Spring` for linkage with the engineered-feature run.

## 4. Data-quality finding: product count is missing

The publish-ready aggregate contains `retail_color_observation_count`, but `retail_product_count` is blank for all 136 rows.

Therefore:

- retail observation count is currently available;
- distinct retailer count is currently available;
- product count cannot yet be used as an adoption metric;
- Stage 2 must not silently substitute observation count for product count without documenting the distinction.

The coverage review output retains all 136 rows for this issue:

```text
files/stage1output_retail_outcome_coverage_review_20261202.csv
```

This is a review flag, not an NBS mapping failure.

## 5. Prior-stage reconciliation flag

The earlier row-level temporal-validation file reports a different mapped population than the Stage 4 publish aggregate:

| Prior output | Rows | Distinct mapped NBS IDs |
|---|---:|---:|
| Stage 3 row-level temporal validation | 181,721 total; 47,474 mapped | 31 |
| Stage 4 publish-ready aggregate | 136 aggregate rows; 83,728 observations | 136 |

This indicates that the Stage 3 and Stage 4 files were produced from different mapping populations or aggregation inputs. Stage 2 must record and reconcile this lineage before producing a final retail adoption score.

The Stage 4 aggregate remains the current Part 2 input candidate because it is explicitly marked `validated_published_projection`, but the row-count discrepancy must not be hidden.

## 6. Stage 1 outputs

Full source profile:

```text
files/stage1output_retail_outcome_source_profile_20261202.csv
```

Coverage review:

```text
files/stage1output_retail_outcome_coverage_review_20261202.csv
```

## 7. Stage 1 decision

**Proceed to Stage 2 with a reconciliation requirement.**

Stage 2 may aggregate the 136 NBS rows using observation count and retailer count, but it must:

1. document the Stage 3/Stage 4 population difference;
2. preserve the Stage 4 source lineage;
3. flag missing product counts; and
4. avoid assigning a final retail adoption label until the metric basis is approved.

No database changes occurred in Stage 1.

## 8. Traceability

- Stage 0: `files/stage0output_retail_outcome_scope_policy_20261201.md`
- Part 2 specification: `docs/RETAIL_VALIDATION_DATASET_PART2_FINAL_STAGING_AND_OUTCOME_LINKAGE_20261201.md`
- Prior Stage 3 validation: `files/stage3output_retail_nbs_temporal_validation_20261201.csv`
- Prior Stage 4 publish output: `files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv`
- Profile script: `scripts/stage1_profile_retail_outcome.py`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-02 00:30 PST

Stage 1 confirmed full NBS and temporal coverage for the 136-row publish aggregate, identified missing product counts for every row, and recorded a prior-stage population discrepancy for Stage 2 reconciliation. No data was changed.
