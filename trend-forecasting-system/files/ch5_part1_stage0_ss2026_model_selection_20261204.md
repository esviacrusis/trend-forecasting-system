# Chapter 5 → Part 1 → Stage 0 — SS2026 model selection

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **COMPLETE**  
Execution type: read-only artifact selection

## Active SS2026 scoring decision

- Active target: **`editorial_label`**.
- Active model artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`.
- SS2026 feature run to score: `83204b96-7128-4dc4-9c58-89a923f6488e`.
- Editorial output is an SS2026 forecast subject to later editorial outcome validation.

## Provisional retail decision

- Retail artifact: `artifacts/trend_model_retail_ss2025_20261204.joblib`.
- Target: `retail_adoption_label`.
- Status: **provisional-only; not the active SS2026 scoring path** because an SS2026 retail outcome dataset is unavailable.

## Artifact checks

- Editorial artifact version: `model4_rf_editorial_v1`
- Editorial target: `editorial_label`
- Editorial feature columns: **14**
- Editorial validation method: `none; single-year MVP dataset`
- Retail artifact version: `model4_rf_retail_adoption_v1`
- Shared feature schema: **True**

## Decision

Stage 0 is complete. The editorial model is selected as the only active SS2026 scoring target. The retail model is retained for separate provisional analysis only. No predictions were generated and no database rows were changed.

## Next action

Proceed to Chapter 5 → Part 1 → Stage 1 to compare the selected artifact schema with the frozen SS2026 engineered-feature schema.
