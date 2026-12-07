# Chapter 6 → Part 3 → Stage 3 — SS2026 editorial model versus proxy

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH COMPARISON LIMITATIONS**  
Execution type: read-only comparative evaluation

Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`  
Evaluation rows: **48**  
Actual positives: **19**  
Actual negatives: **29**

## Comparison

| Metric | Editorial model | Proxy baseline |
|---|---:|---:|
| F1 | 0.000000 | 0.129032 |
| ROC-AUC | 0.513612 | 0.333938 |
| PR-AUC | 0.521410 | 0.354955 |
| Accuracy | 0.604167 | 0.437500 |
| Precision | 0.000000 | 0.166667 |
| Recall | 0.000000 | 0.105263 |
| Balanced accuracy | 0.500000 | 0.380218 |

## Proxy configuration

- Proxy score: existing composite proxy implementation in `train_trend_model.py`.
- Proxy threshold: top 30% of the SS2026 feature-run proxy score distribution (`0.597097`).
- Proxy positive labels in the full 236-row feature run: **71**.
- Proxy positive labels in the 48-row evaluation set: **12**.

## Findings

- The editorial model and proxy are compared on the same 48 conflict-free linked colors.
- The proxy is a descriptive baseline, not the approved target model.
- Neither comparison is a complete SS2026 evaluation because unresolved NBS colors, conflicting NBS rollups, and unlinked colors are excluded.
- Retail model comparison and retail metrics are unavailable because there is no SS2026 retail outcome dataset.

## Decision

The comparative result is recorded for governance and interpretation. It does not authorize threshold changes, retraining, or production deployment.

## Next action

Proceed to Chapter 6 → Part 3 → Stage 4 for evaluation-report sign-off.
