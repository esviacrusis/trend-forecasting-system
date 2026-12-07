# Retail Part 2 Stage 2 Output — Adoption Aggregation and Source Reconciliation

**Stage:** 2 — Aggregate retail adoption observations  
**Execution date:** 2026-12-02  
**Status:** COMPLETE WITH RECONCILIATION HOLD  
**Database writes:** None

## 1. Aggregation input

Current Part 2 aggregate input:

```text
files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv
```

The Stage 4 publish output was used as the current authoritative aggregate candidate because it is explicitly marked as validated and publish-ready.

## 2. Aggregation results

| Measure | Result |
|---|---:|
| Stage 4 aggregate input rows | 136 |
| Aggregated NBS color rows | 136 |
| Total retail color observations | 83,728 |
| Outcome period | 2025-01-01 through 2025-07-31 |
| Normalized season/year | Spring 2025 |
| NBS IDs with unresolved mapping | 0 |
| `retail_adoption_label_candidate` assigned | 0 |
| `retail_adoption_score` assigned | 0 |
| Product counts available | 0 of 136 |

Stage 2 preserves observation count and retailer count but does not assign an adoption score or label. The label policy remains a Stage 3 decision after source reconciliation.

## 3. Source reconciliation results

The earlier Stage 3 row-level validation file was compared with the Stage 4 publish aggregate.

| Source population | Rows | Distinct NBS IDs |
|---|---:|---:|
| Stage 3 mapped row-level observations | 47,474 | 31 |
| Stage 4 publish aggregate observations | 83,728 | 136 |
| Union of NBS IDs | — | 152 |
| NBS IDs present in both | — | 15 |
| Stage 4-only NBS IDs | — | 121 |
| Stage 3-only NBS IDs | — | 16 |

The two files are not interchangeable. They represent different mapping populations or processing versions and require lineage reconciliation before the retail adoption label is treated as final.

Detailed reconciliation output:

```text
files/stage2output_retail_adoption_source_reconciliation_20261202.csv
```

## 4. Product-count limitation

`retail_product_count` is blank in all 136 Stage 4 aggregate rows. Stage 2 therefore does not infer product count from observation count and does not use product count in a score.

Available metrics are currently:

- retail color observation count;
- retailer count;
- source color-term count;
- validated NBS mapping status and confidence.

## 5. Output

Aggregated outcome candidate file:

```text
files/stage2output_retail_adoption_aggregated_20261202.csv
```

The output contains one row per NBS color and retains:

- NBS hierarchy;
- Spring 2025 season/year;
- outcome window;
- observation count;
- retailer count;
- source-term count;
- mapping status/confidence;
- source stage/file; and
- explicit blank label and score fields pending policy approval.

## 6. Stage 2 decision

**Aggregation is complete, but Stage 3 label assignment is on hold until the Stage 3/Stage 4 population discrepancy is resolved.**

The next action is to determine why the row-level validation contains 31 mapped NBS IDs while the publish aggregate contains 136. The reconciliation must establish:

1. which input population is authoritative;
2. whether the Stage 4 aggregate includes a later or broader mapping crosswalk;
3. which retail source run IDs produced each population; and
4. whether observation counts are comparable across the two outputs.

No retail adoption labels or database rows were created.

## 7. Traceability

- Stage 1 report: `files/stage1output_retail_outcome_source_profile_20261202.md`
- Stage 1 profile: `files/stage1output_retail_outcome_source_profile_20261202.csv`
- Stage 4 publish input: `files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv`
- Stage 3 row-level comparison: `files/stage3output_retail_nbs_temporal_validation_20261201.csv`
- Aggregation script: `scripts/stage2_aggregate_retail_outcome.py`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-02 00:45 PST

Stage 2 aggregated the 136-row publish candidate and formally recorded the discrepancy between Stage 3 and Stage 4 retail populations. Label assignment remains deferred until reconciliation is complete. No data was changed.
