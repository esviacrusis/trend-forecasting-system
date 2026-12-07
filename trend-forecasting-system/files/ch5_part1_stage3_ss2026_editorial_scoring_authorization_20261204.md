# Chapter 5 → Part 1 → Stage 3 — SS2026 editorial scoring authorization

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **AUTHORIZED**  
Execution type: read-only code and lineage authorization audit

## Authorized target

- Target: `editorial_label`
- Artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`
- Artifact version: `model4_rf_editorial_v1`
- Feature run ID: `83204b96-7128-4dc4-9c58-89a923f6488e`
- Scope: `Spring 2026`
- Prediction run ID: generated separately by the prediction execution

## Approved command

```bash
python build_model_predictions.py \
  --artifact-path artifacts/trend_model_editorial_ss2025_20261204.joblib \
  --feature-run-id 83204b96-7128-4dc4-9c58-89a923f6488e \
  --season Spring \
  --year 2026 \
  --target editorial_label
```

## Checks

- SS2026 feature rows available: **236**
- Predictions currently written: **0**
- The prediction entry point now scopes features to the approved run, checks the target, and uses the artifact version for model persistence.
- No predictions were generated during this authorization stage.

## Decision

Editorial scoring is authorized for the approved SS2026 feature run. Retail scoring remains outside this authorization.

## Next action

Proceed to Chapter 5 → Part 2 → Stage 0 to execute the authorized editorial prediction command.
