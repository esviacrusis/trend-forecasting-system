# Stage 3 Outcome-Validation Dataset

**Execution date:** 2026-12-02  
**Feature run:** `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`  
**Status:** Complete; staging output only

## Purpose

Build the outcome-validation dataset for the 80-row engineered-feature run. The dataset preserves every engineered-feature row and attaches the available editorial and retail outcomes by `feature_id`. It does not combine the two outcomes into a single target and does not write to the database.

## Inputs

| Input | Result |
|---|---:|
| Engineered-feature rows for the target run | 80 |
| Editorial ground-truth rows available in the database | 5 |
| Frozen retail outcome rows prepared in Stage 2 | 40 |
| Distinct feature IDs in the output | 80 |

Retail input used: `stage5output_retail_outcome_training_dataset_20261202.csv`.

## Coverage result

| Outcome coverage status | Rows | Meaning |
|---|---:|---|
| `both` | 4 | Editorial and retail outcomes are available |
| `editorial_only` | 1 | Editorial outcome is available; retail outcome is absent |
| `retail_only` | 36 | Retail outcome is available; editorial outcome is absent |
| `neither` | 39 | Neither outcome is available for the feature row |
| **Total** | **80** | All feature rows retained |

Column-level checks:

- `editorial_label`: 5 positive labels; 75 `NULL`.
- `retail_adoption_label`: 40 provisional positive labels; 40 `NULL`.
- `retail_label_status`: 40 `provisional_positive_presence`; 40 `NULL`.
- No negative labels were created.
- No adoption scores were fabricated; unavailable scores remain `NULL`.
- No duplicate `feature_id` values were found.

## Output columns added

The staged CSV retains the engineered-feature columns and adds:

`editorial_label`, `editorial_label_source`, `editorial_label_method`, `editorial_annotated_at`, `retail_adoption_label`, `retail_label_status`, `retail_adoption_score`, `retail_observation_count`, `retail_product_count`, `retail_retailer_count`, `retail_source_color_term_count`, `editorial_outcome_window_start`, `editorial_outcome_window_end`, `retail_outcome_window_start`, `retail_outcome_window_end`, and `outcome_coverage_status`.

## Interpretation and limitations

This is an outcome-coverage handoff, not yet a finalized supervised-learning target table. Editorial and retail labels remain separate validation points. The 40 retail positives are provisional presence labels under the approved January 1–July 31, 2025 retail window; the retail source does not currently provide approved negative coverage or complete product counts. Therefore, the output must not yet be used to claim a definitive combined `high_impact` label.

The 39 `neither` rows and the 36 `retail_only` rows are expected under the current partial coverage and should remain visible for coverage review rather than being silently removed.

## Output

`stage3output_outcome_validation_dataset_20261202.csv`

Next stage: Stage 4 coverage and agreement review. No database ingestion is performed by this stage.
