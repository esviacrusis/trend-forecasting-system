# Part 2 — Retail Validation Dataset

## Final Technical Documentation and Staging Process

**Document date:** 2026-12-01  
**Status:** Final planning and execution guide; Part 2 outcome linkage not yet executed

## 1. Purpose

Part 2 defines how retail product observations become an outcome-side validation dataset for Spring/Summer 2025.

Retail data is not a pre-forecast feature in this design. It is a post-forecast market-adoption signal used as part of `Y` validation alongside editorial ground truth.

```text
Vogue/runway + social + Google Trends
        → engineered_features = X

Editorial ground truth + retail adoption
        → outcome validation = Y
```

## 2. Scope and temporal policy

| Item | Approved value |
|---|---|
| Forecast season | Spring/Summer 2025 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Scrape/collection year | 2026, retained as collection metadata only |
| Canonical color standard | NBS-aligned `color_canonical` |
| Target feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Retail role | Post-forecast adoption validation |
| Negative-label policy | Not automatically inferred from missing retail presence |

The observation period and collection year must remain separate. A 2026 scrape may provide evidence about 2025-dated product observations, but it must not be represented as a 2026 outcome period.

## 3. Relationship to prior retail staging

The retail data-engineering staging process previously produced the following outputs:

- raw source profile and temporal policy;
- NBS-normalized retail observations;
- unresolved color-term review;
- temporal validation;
- Pantone-assisted NBS validation and publish preparation.

Primary prior outputs include:

```text
files/stage2output_retail_pantone_nbs_mapped_20261201.csv
files/stage3output_retail_nbs_temporal_validation_20261201.csv
files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv
```

The prior process made the retail observations NBS-compatible. This Part 2 process begins after that work and converts the validated observations into an outcome-side dataset linked to the current engineered-feature run.

## 4. Current source and destination design

### Source tables

```text
retail_products
retail_product_colors
```

The source observations should retain:

- product ID;
- retailer;
- observed date;
- raw color text;
- canonical NBS `color_id`;
- NBS mapping status and confidence;
- availability or assortment status;
- source run ID;
- category and product context.

### Outcome-side output

The immediate Part 2 output is a controlled retail outcome dataset or staging file keyed by:

```text
color_id + season + year + outcome window
```

The current system does not require retail outcome columns in `engineered_features`. A future dedicated `retail_ground_truth` table may be added if persistent database storage is needed.

## 5. Retail outcome definitions

The first implementation should retain separate measures before collapsing them into a binary label:

```text
retail_product_count
retail_observation_count
retail_distinct_retailer_count
retail_active_period_count
retail_adoption_score
retail_adoption_label
```

Suggested initial adoption rule:

```text
retail_adoption_label = 1
when the color has validated, in-window retail presence meeting the approved minimum coverage rule
```

The minimum coverage rule must be documented before assigning `retail_adoption_label = 0`. Absence from the available retail source is not automatically confirmed non-adoption.

## 6. Part 2 staging process

### Stage 0 — Scope and outcome-policy freeze

Actions:

- confirm SS2025 scope;
- confirm the retail outcome window: 2025-01-01 through 2025-07-31;
- confirm the collection year is retained separately as metadata;
- confirm NBS-only canonical color IDs;
- confirm target feature run;
- confirm that retail is outcome-side Y data;
- defer negative-label creation until coverage is approved.

Expected output:

```text
stage0output_retail_outcome_scope_policy_20261201.md
```

Exit criteria: scope, dates, NBS key, feature run, and label policy are frozen.

### Stage 1 — Profile the validated retail package

Actions:

- load the prior validated/publish-prepared retail output;
- confirm row count and distinct products;
- confirm date coverage against 2025-01-01 through 2025-07-31;
- confirm NBS ID validity against `color_canonical`;
- confirm retailer/category coverage;
- identify unresolved or out-of-window records.

Expected outputs:

```text
stage1output_retail_outcome_source_profile_20261201.md
stage1output_retail_outcome_source_profile_20261201.csv
```

Exit criteria: source coverage and NBS validity are documented.

### Stage 2 — Aggregate retail adoption observations

Actions:

Aggregate validated product observations by:

```text
color_id + season + year + outcome window
```

Calculate:

- distinct product count;
- total retail observations;
- distinct retailer count;
- active month or period count;
- in-window presence flag;
- mapping and source coverage summaries.

Expected outputs:

```text
stage2output_retail_adoption_aggregated_20261201.csv
stage2output_retail_adoption_aggregated_20261201.md
```

Exit criteria: one auditable outcome aggregate exists per canonical color grain.

### Stage 3 — Apply the retail adoption policy

Actions:

- apply the approved minimum retail coverage rule;
- assign `retail_adoption_label = 1` only where the rule is satisfied;
- classify insufficient coverage separately;
- do not create unsupported negative labels;
- preserve the raw adoption metrics alongside the label.

Expected outputs:

```text
stage3output_retail_adoption_labeled_20261201.csv
stage3output_retail_adoption_label_validation_20261201.md
```

Exit criteria: label decisions are reproducible from documented metrics and policy.

### Stage 4 — Link retail outcomes to engineered features

Actions:

Join retail outcome aggregates to the selected engineered-feature run using:

```text
color_id
season = Spring
year = 2025
run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

The output must distinguish:

- linked retail outcomes;
- valid retail colors without a feature row;
- feature rows without retail evidence; and
- insufficient-coverage records.

Expected outputs:

```text
stage4output_retail_feature_linkage_20261201.csv
stage4output_retail_unlinked_outcomes_20261201.csv
```

Exit criteria: every linked outcome has exactly one valid `feature_id` and retains the source run and outcome window.

### Stage 5 — Prepare the outcome-side training dataset

Actions:

Create a controlled training/evaluation output containing:

```text
feature_id
color_id
season
year
feature_run_id
retail_outcome_window_start
retail_outcome_window_end
retail_adoption_label
retail_adoption_score
retail_product_count
retail_observation_count
retail_distinct_retailer_count
retail_source_run_id
```

This output is joined with editorial outcomes and engineered features at training/evaluation time. It is not written into `engineered_features`.

Expected outputs:

```text
stage5output_retail_outcome_training_dataset_20261201.csv
stage5output_retail_outcome_training_dataset_20261201.md
```

Exit criteria: outcome rows are linked, temporally valid, NBS-aligned, and ready for a later supervised-training join.

## 7. Leakage-control contract

For SS2025:

```text
X feature window: 2024-08-01 through 2024-11-30
Y retail window: 2025-01-01 through 2025-07-31
```

Rules:

1. Retail observations from the outcome window must not be copied into the pre-forecast feature vector.
2. `engineered_features` must be frozen before retail outcomes are joined.
3. Collection year and observation year must remain separate.
4. Missing retail evidence must be distinguished from confirmed non-adoption.
5. All outcome joins must retain feature-run and retail-run lineage.

## 8. Acceptance criteria

Part 2 is complete when:

- all loaded retail colors use valid NBS `color_id` values;
- observation dates are within the approved outcome window or explicitly excluded;
- collection year is not confused with outcome year;
- retail aggregates are unique at color/season/year/outcome-window grain;
- adoption labels are based on a documented coverage rule;
- insufficient coverage is not silently converted to zero;
- linked outcomes match the selected engineered-feature run;
- no retail outcome columns are added to `engineered_features`;
- the final output can be joined to editorial outcomes for supervised evaluation.

## 9. Relationship to Part 1

Part 1 and Part 2 remain separate until the final training/evaluation join:

```text
Part 1: editorial_ground_truth
Part 2: retail outcome dataset
                 ↓
controlled outcome-label join
                 ↓
evaluation/training dataset
```

Separate editorial and retail labels should be retained before approving a combined `validated_high_impact_label`.

## 10. Execution boundary

This document finalizes the Part 2 plan. It does not execute staging, alter retail tables, create labels, or modify `engineered_features`.

Execution begins when Stage 0 is explicitly requested.

## 11. Traceability

- Prior retail data-engineering staging: `docs/RETAIL_DATASET_STAGING_PROCESS_20261130.md`
- Part 1 editorial specification: `docs/EDITORIAL_GROUND_TRUTH_FINAL_STAGING_AND_INGESTION_20261201.md`
- Outcome-label specification: `docs/OUTCOME_LABELS_PROXY_EDITORIAL_RETAIL_SPEC_20261201.md`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Source tables: `public.retail_products`, `public.retail_product_colors`

### Revision notation — 2026-12-01 23:59 PST

Part 2 documentation was finalized to distinguish prior retail NBS normalization from the new retail outcome-linkage process. Retail remains Y-side validation data and is not added to `engineered_features`. No data was changed.
