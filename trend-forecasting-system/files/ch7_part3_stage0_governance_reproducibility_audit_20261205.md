# Chapter 7 → Part 3 → Stage 0 — Governance and reproducibility audit

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH DOCUMENTED RESEARCH LIMITATIONS**  
Execution type: read-only lineage, schema, artifact, and reproducibility audit

## Lineage checks

| Check | Result |
|---|---|
| SS2026 feature run exists and is closed | PASS |
| SS2026 prediction run exists and is closed | PASS |
| Prediction run records feature run ID | PASS |
| Feature-row unique key | 236 rows / 236 unique |
| Prediction-row unique key | 236 rows / 236 unique |
| NBS reference consistency | `NBS-SP-440` across feature run |
| NBS mapping consistency | `nbs-only-reset-20261130` across feature run |
| Editorial artifact exists | PASS |
| Feature builder source exists | PASS |
| Prediction builder source exists | PASS |
| Shared feature-preparation source exists | PASS |

## Frozen identifiers

- Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`
- Prediction run: `674dbba9-0931-49ec-8617-7460703f76e7`
- Model artifact: `model4_rf_editorial_v1`
- Target: `editorial_label`
- Scope: `Spring 2026`
- Feature window: `2025-08-01` through `2025-11-30`

## Reproducibility requirements

The current run is reproducible when the following are preserved together:

- source code versions for `build_engineered_features.py`, `build_model_predictions.py`, and `model_pipeline_common.py`;
- the explicit feature-window and season/year parameters;
- the feature run and prediction run UUIDs;
- the model artifact;
- the NBS reference and mapping versions; and
- the outcome-policy and evaluation-stage reports.

## Governance limitations

- The model is research-only and trained on one season.
- SS2026 editorial evaluation is partial because of unresolved NBS mappings, conflicting NBS rollups, and unlinked colors.
- No SS2026 retail outcome dataset exists.
- Google Trends coverage is sparse.
- No production monitoring or deployment authorization exists.

## Decision

The SS2026 feature and prediction pipeline has sufficient lineage and unique-key controls for reproducible research execution. It is not approved for production deployment. Future runs must retain explicit run IDs and must not reuse feature run IDs as prediction run IDs.

## Next action

Proceed to Chapter 7 → Part 3 → Stage 1 to review leakage controls, NBS mapping versions, and outcome policies.
