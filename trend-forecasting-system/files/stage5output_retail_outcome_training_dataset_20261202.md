# Retail Part 2 Stage 5 Output — Outcome-Side Training Dataset

**Stage:** 5 — Prepare outcome-side training dataset  
**Execution date:** 2026-12-02  
**Status:** COMPLETE / READY FOR CONTROLLED JOIN  
**Database writes:** None

## 1. Input

```text
files/stage4output_retail_feature_linkage_20261202.csv
```

Only retail outcomes linked to a valid feature row in the selected engineered-feature run were included.

## 2. Output results

| Measure | Result |
|---|---:|
| Linked retail input rows | 40 |
| Output rows | 40 |
| Distinct feature IDs | 40 |
| `retail_adoption_label = 1` | 40 |
| Negative labels | 0 |
| Adoption scores populated | 0 |
| Feature window | 2024-08-01 through 2024-11-30 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |

## 3. Output file

```text
files/stage5output_retail_outcome_training_dataset_20261202.csv
```

The dataset contains:

- feature ID and canonical NBS color ID;
- season/year;
- feature run and feature window;
- retail outcome window;
- provisional retail adoption label;
- observation count;
- retailer count;
- source color-term count;
- NBS mapping status/confidence;
- period basis;
- source stage and source file; and
- outcome-dataset status.

## 4. Interpretation

The label means:

```text
validated in-window retail presence across at least one retailer
```

It does not mean unit sales, revenue, demand volume, or confirmed high commercial impact.

`retail_adoption_score` remains blank because product counts were not available in the publish aggregate and no intensity score was approved.

## 5. Use in the ML workflow

This is an outcome-side dataset. It should be joined with:

```text
engineered_features = X
editorial_ground_truth = editorial Y component
retail outcome dataset = retail Y component
```

The retail outcomes must not be inserted into the pre-forecast `engineered_features` table.

The 96 unlinked retail outcomes remain outside this dataset and are retained in:

```text
files/stage4output_retail_unlinked_outcomes_20261202.csv
```

They must not be converted into negative labels.

## 6. Stage 5 decision

**Retail Part 2 staging is complete.** The outcome-side dataset is ready for a controlled join with editorial ground truth and engineered features. No database table was modified.

Before supervised model training, the project should decide whether to use:

- editorial and retail labels separately;
- an editorial AND retail rule;
- an editorial OR retail rule; or
- a governed composite outcome score.

## 7. Traceability

- Stage 4 linkage: `files/stage4output_retail_feature_linkage_20261202.csv`
- Stage 4 report: `files/stage4output_retail_feature_linkage_20261202.md`
- Training dataset: `files/stage5output_retail_outcome_training_dataset_20261202.csv`
- Preparation script: `scripts/stage5_prepare_retail_outcome_training_dataset.py`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-02 02:00 PST

Stage 5 prepared 40 linked retail outcomes for later training/evaluation joining. Product-based intensity scoring and negative labels remain deferred. No data was changed.
