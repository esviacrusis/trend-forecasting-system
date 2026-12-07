# Chapter 7 → Part 2 → Stage 3 — Future retraining authorization

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **AUTHORIZED DESIGN — NO RETRAINING EXECUTED**  
Execution type: model-governance and contract approval

## Approved future model versions

| Target | Future model version | Status |
|---|---|---|
| Editorial | `model5_rf_editorial_multiseason_v1` | Approved naming/design only |
| Retail | `model5_rf_retail_multiseason_v1` | Conditional; requires approved retail outcomes |

The existing `model4_rf_editorial_v1` artifact remains unchanged and remains the current research artifact. No new artifact was created.

## Approved target policies

### Editorial

`editorial_complete_article_universe_nbs_conflict_null_v1_20261205`

- Use `editorial_label=1` when the mapped NBS color is present in the approved article universe.
- Use `editorial_label=0` only after complete article-universe review confirms absence.
- Use `NULL` for unresolved NBS mappings or conflicting NBS rollups.
- Aggregate to one row per authoritative NBS/feature color before training.

### Retail

`retail_presence_approved_coverage_v2_20261204`

- Train separately from editorial.
- Use presence/adoption only, not demand intensity or sales strength.
- Require approved retailer, product, and observation-window coverage before assigning negatives.
- Keep retail excluded when the required outcome dataset is unavailable.

## Approved feature contract

- NBS reference: `NBS-SP-440`.
- Feature grain: `(color_id, season, year, feature_window_start, feature_window_end, run_id)`.
- Feature columns: the current 14-column model contract in `model_pipeline_common.py`.
- Inputs: runway/Vogue, social platform signals, and Google Trends when temporally eligible.
- Editorial and retail outcomes remain outside pre-forecast `engineered_features`.
- Every build and prediction must use explicit season/year and run IDs.

## Required future evaluation design

- Train on approved SS2025 and SS2026 records only after SS2026 label governance is complete.
- Keep SS2027, or the next complete season, untouched for holdout evaluation.
- Do not tune thresholds, calibration, or feature policy using the holdout season.
- Report F1, ROC-AUC, PR-AUC, accuracy, precision, recall, balanced accuracy, calibration, and confusion matrix.
- Report source coverage and NBS exclusions alongside model metrics.

## Decision

The future retraining design is authorized. This authorization does not authorize immediate retraining, artifact replacement, threshold changes, production deployment, or retail modeling without the required retail outcome data.

## Next action

Proceed to Chapter 7 → Part 3 → Stage 0 for the governance and reproducibility audit.
