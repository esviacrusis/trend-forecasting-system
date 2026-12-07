# Chapter 7 → Part 1 → Stage 1 — Season comparison table

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH COMPARISON LIMITATIONS**  
Execution type: season-level comparison assembly; no database mutation

## Season comparison

| Measure | SS2025 | SS2026 |
|---|---:|---:|
| Engineered-feature rows | 320 | 236 |
| Feature runs | 3 | 1 |
| Persisted editorial predictions | 0 | 236 |
| Usable editorial evaluation rows | unavailable | 48 |
| Editorial positives in usable evaluation | unavailable | 19 |
| Editorial negatives in usable evaluation | unavailable | 29 |
| Editorial F1 | unavailable | 0.000 |
| Editorial ROC-AUC | unavailable | 0.514 |
| Editorial PR-AUC | unavailable | 0.521 |
| Editorial accuracy | unavailable | 0.604 |
| Editorial balanced accuracy | unavailable | 0.500 |
| Retail metrics | unavailable | unavailable |

## Season-specific lineage

### SS2025

- Feature data exists across three runs.
- No comparable persisted editorial prediction run exists in `model_predictions`.
- Five legacy editorial labels exist, but they are all positive and lack season/year columns.
- SS2025 editorial performance is therefore not calculable as a comparable out-of-time metric set.

### SS2026

- Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`.
- Prediction run: `674dbba9-0931-49ec-8617-7460703f76e7`.
- Metrics use 48 conflict-free linked colors from the SS2026 editorial staging process.
- Sixteen conflicting NBS rollups, 41 unresolved-NBS source rows, and nine feature-unlinked NBS colors were excluded.

## Decision

The season comparison table is complete as a coverage-aware descriptive table. It must not be interpreted as evidence that SS2026 performance improved or declined relative to SS2025 because comparable SS2025 editorial predictions and labels are unavailable.

Retail comparison is unavailable for SS2026 because no SS2026 retail outcome dataset exists.

## Next action

Proceed to Chapter 7 → Part 1 → Stage 2 to compare source coverage and identify coverage drift by season.
