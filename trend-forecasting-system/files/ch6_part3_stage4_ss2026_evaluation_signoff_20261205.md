# Chapter 6 → Part 3 → Stage 4 — SS2026 evaluation report sign-off

Sign-off date: 2026-12-05 (America/Los_Angeles)  
Status: **SIGNED OFF WITH MATERIAL LIMITATIONS**  
Execution type: evaluation-report consolidation; no database mutation

## Approved evaluation lineage

| Item | Value |
|---|---|
| Training season | SS2025 |
| Evaluation season | SS2026 |
| Model | `model4_rf_editorial_v1` |
| Target | `editorial_label` |
| Feature run | `83204b96-7128-4dc4-9c58-89a923f6488e` |
| Prediction run | `674dbba9-0931-49ec-8617-7460703f76e7` |
| NBS reference | `NBS-SP-440` |
| Editorial outcome window | 2026-01-01 through 2026-07-31 |

## Editorial evaluation result

Metrics were calculated on **48 conflict-free linked colors**:

| Metric | Result |
|---|---:|
| F1 | 0.000 |
| ROC-AUC | 0.514 |
| PR-AUC | 0.521 |
| Accuracy | 0.604 |
| Precision | 0.000 |
| Recall | 0.000 |
| Balanced accuracy | 0.500 |
| Brier score | 0.306 |
| Log loss | 0.926 |

Confusion matrix:

| | Predicted 0 | Predicted 1 |
|---|---:|---:|
| Actual 0 | 29 | 0 |
| Actual 1 | 19 | 0 |

## Proxy comparison

The editorial model had stronger continuous ranking metrics than the proxy on the same evaluation rows:

| Metric | Editorial model | Proxy |
|---|---:|---:|
| ROC-AUC | 0.514 | 0.334 |
| PR-AUC | 0.521 | 0.355 |
| F1 | 0.000 | 0.129 |

The proxy remains a descriptive baseline and is not the approved target model.

## Material limitations

- The evaluation denominator is 48 of 236 forecast colors.
- Sixteen NBS colors had conflicting source labels and were excluded rather than assigned an arbitrary label.
- Forty-one source rows had unresolved NBS numbers.
- Nine approved NBS colors were not present in the SS2026 feature run.
- The model produced no positive binary predictions at the 0.50 threshold.
- The model was trained on one season and has no multi-season training validation.
- Google Trends coverage was sparse in the SS2026 feature run.
- No SS2026 retail outcome dataset exists; retail metrics and retail confusion matrices are unavailable.

## Sign-off decision

The SS2025-to-SS2026 editorial evaluation is approved as a **partial research evaluation record**. It is suitable for documenting the current pipeline result and identifying model/coverage weaknesses. It is not evidence of production readiness, validated commercial performance, or demand intensity.

No threshold change, retraining, or production deployment is authorized by this sign-off.

## Chapter 6 completion

Chapter 6 editorial outcome linkage and evaluation is complete with documented limitations. Retail validation remains deferred. The next execution structure is Chapter 7 → Part 1 → Stage 0 for multi-season comparison and governance.
