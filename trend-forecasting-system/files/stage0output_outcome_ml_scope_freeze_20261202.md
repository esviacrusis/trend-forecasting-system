# Stage 0 Outcome-Based ML Scope Freeze

**Execution date:** 2026-12-02  
**Status:** Complete; scope frozen for staged implementation

## Confirmed scope

| Item | Frozen value |
|---|---|
| Target feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Season/year | Spring 2025 |
| Feature rows | 80 |
| Feature window | 2024-08-01 through 2024-11-30 |
| Editorial outcome window | 2025-01-01 through 2025-07-31 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Proxy artifact | `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib` |
| Proxy role | Baseline comparison only |

## Boundary decisions

- `engineered_features` remains the pre-forecast input table (`X`).
- Editorial and retail remain post-forecast outcomes (`Y`).
- Editorial and retail will not be copied into `engineered_features`.
- The proxy model will not be rerun during this staged transition.
- `build_engineered_features.py` will not be rerun during Stage 0.
- Missing outcome evidence remains `NULL`.
- No combined `validated_high_impact_label` is created.
- No database changes are performed in Stage 0.

## Current baseline evidence

- Editorial outcomes: 5 positive labels.
- Retail outcomes: 40 provisional positive-presence labels.
- Rows with either outcome: 41 of 80.
- Rows with neither outcome: 39 of 80.
- No approved negative-label coverage is currently available.

## Stage 0 result

The scope is frozen for the next stages. The next authorized action is **Stage 1 — Expand and audit editorial outcomes**.

Stage 1 must review editorial evidence and mapping status before any outcome-based training dataset is created.
