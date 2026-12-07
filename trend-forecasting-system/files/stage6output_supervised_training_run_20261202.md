# Stage 6 Outcome-Based Training Mode Implementation

**Implementation date:** 2026-12-02  
**Status:** Complete; training mode implemented but execution gated

## Changes implemented

`train_trend_model.py` now supports explicit target selection:

```text
--target proxy
--target editorial_label
--target retail_adoption_label
```

The default remains `--target proxy`, preserving the existing proxy workflow.

For an outcome target, the training workflow now:

1. requires an explicit `--run-id`;
2. reads the governed Stage 4 outcome CSV;
3. filters to the selected feature run;
4. excludes null target labels;
5. joins the selected target to `engineered_features` by `feature_id`;
6. validates one-to-one linkage and duplicate keys;
7. uses only `FEATURE_COLUMNS` as model inputs; and
8. records the target name, label definition, and outcome policy version in the model artifact.

## Safety gate verified

The new retail-target command was tested against the current governed dataset:

```text
Target retail_adoption_label contains only one class ([1]);
approved negative-label coverage is required before supervised training.
```

The command correctly stopped before creating a model artifact. This is expected and required under the current positive-only policy.

## Validation checks

- Python syntax validation passed.
- CLI help shows the new target and outcome-dataset arguments.
- Current proxy default path was not executed or altered by this stage.
- Outcome-target training was intentionally blocked by the one-class guard.
- No database rows were inserted or updated.
- No model artifact was created by the blocked outcome-training test.

## Example commands for a future authorized run

Retail target:

```bash
python train_trend_model.py \
  --target retail_adoption_label \
  --run-id bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7 \
  --outcome-dataset files/stage4output_governed_outcome_training_dataset_20261202.csv \
  --artifact-path artifacts/trend_model_retail_adoption_v1.joblib
```

Editorial target:

```bash
python train_trend_model.py \
  --target editorial_label \
  --run-id bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7 \
  --outcome-dataset files/stage4output_governed_outcome_training_dataset_20261202.csv \
  --artifact-path artifacts/trend_model_editorial_v1.joblib
```

These commands must remain blocked until the selected target contains approved positive and negative classes with sufficient coverage.

## Boundary confirmation

- The proxy model remains the baseline.
- Outcome fields are not predictors.
- Editorial and retail targets remain separate.
- `engineered_features` remains unchanged.
- No combined `validated_high_impact_label` was created.

Next stage: Stage 7 — time-aware supervised-model evaluation after target coverage is approved.
