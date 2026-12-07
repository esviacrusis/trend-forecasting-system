# Chapter 5 → Part 1 → Stage 2 — SS2026 editorial prediction lineage

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **COMPLETE WITH LINEAGE IMPLEMENTATION NOTE**  
Execution type: read-only lineage freeze and database audit

## Frozen editorial lineage

| Lineage item | Approved value |
|---|---|
| Target | `editorial_label` |
| Model artifact | `artifacts/trend_model_editorial_ss2025_20261204.joblib` |
| Model version | `model4_rf_editorial_v1` |
| Outcome policy | `positive_only_for_validation_v1_20261202` |
| Feature run ID | `83204b96-7128-4dc4-9c58-89a923f6488e` |
| Feature scope | `Spring 2026` |
| Feature window | `2025-08-01` through `2025-11-30` |
| NBS reference | `NBS-SP-440` |
| NBS mapping version | `nbs-only-reset-20261130` |
| Prediction run ID | `Not assigned until prediction execution` |

## Retail boundary

- The retail artifact remains provisional-only and is not part of the active SS2026 scoring lineage.
- No SS2026 retail outcome dataset is available for validation.

## Findings

- The feature run contains 236 rows under one NBS reference and one mapping version.
- No predictions have been written under the feature run ID. A prediction run must receive its own UUID and must not reuse the feature run ID.
- The current predictor still needs explicit artifact and feature-run parameters before execution can preserve this lineage.

## Decision

Stage 2 is complete. The editorial model, feature run, NBS reference, and target policy are frozen. The prediction run UUID will be generated at execution and recorded separately.

## Next action

Proceed to Chapter 5 → Part 1 → Stage 3 to approve the corrected editorial scoring command and target scope.
