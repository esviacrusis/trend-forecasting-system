# Chapter 8 → Part 3 → Stage 3 — SS2026 NBS-Corrected Model versus Proxy

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE WITH COMPARISON LIMITATIONS  
**Execution type:** Read-only comparative evaluation  
**Database writes:** None  
**Model retraining:** None  
**Threshold changes:** None

## 1. Evaluation basis

Both methods were evaluated against the same corrected canonical-NBS dataset:

```text
files/ch8_part2_stage3_ss2026_editorial_nbs_metric_eligible_20261206.csv
```

| Item | Result |
|---|---:|
| Evaluation rows | 63 |
| Actual editorial positives | 21 |
| Actual editorial negatives | 42 |
| Feature run | `83204b96-7128-4dc4-9c58-89a923f6488e` |
| Prediction run | `674dbba9-0931-49ec-8617-7460703f76e7` |

The editorial model uses the frozen Random Forest probability. The proxy uses the existing composite `build_proxy_score` implementation and its preserved top-30%-of-feature-run threshold of `0.5970974576`.

## 2. Performance comparison

| Metric | Editorial Random Forest | Proxy baseline |
|---|---:|---:|
| F1 | 0.000000 | 0.105263 |
| ROC-AUC | 0.494898 | 0.351474 |
| PR-AUC | 0.456097 | 0.302256 |
| Accuracy | 0.666667 | 0.460317 |
| Precision | 0.000000 | 0.117647 |
| Recall | 0.000000 | 0.095238 |
| Balanced accuracy | 0.500000 | 0.369048 |

## 3. Confusion matrices

### Editorial Random Forest

| Actual \ Predicted | 0 | 1 |
|---|---:|---:|
| 0 | 42 | 0 |
| 1 | 21 | 0 |

The Random Forest produced no positive predictions at the `0.50` threshold.

### Proxy baseline

| Actual \ Predicted | 0 | 1 |
|---|---:|---:|
| 0 | 27 | 15 |
| 1 | 19 | 2 |

The proxy produced 17 positive predictions: 2 true positives and 15 false positives.

## 4. Top-K ranking comparison

| Ranking measure | Editorial Random Forest | Proxy baseline |
|---|---:|---:|
| Top-7 precision | 57.14% — 4 of 7 positives | 14.29% — 1 of 7 positives |
| Top-10 precision | 50.00% — 5 of 10 positives | 10.00% — 1 of 10 positives |

## 5. Interpretation

On this corrected evaluation set, the Random Forest ranked editorial-positive colors better than the proxy. Its ROC-AUC and PR-AUC were higher, and its Top-7 and Top-10 precision were substantially better. However, its binary threshold behavior remained unusable for positive-class detection because every probability was below `0.50`.

The proxy generated some positive predictions, but it produced many false positives and performed below the editorial model on ranking and balanced accuracy. The proxy remains a descriptive comparison baseline and is not a replacement target model.

## 6. Limitations

- The comparison covers only 63 of the 98 canonical NBS groups represented in the editorial source.
- Twenty-two groups with conflicting source labels and thirteen groups without a matching prediction were excluded.
- The model and proxy are evaluated post-forecast on one season, not on a prospective multi-season holdout.
- Sparse Google Trends coverage and many `unknown` adoption curves remain feature-quality limitations.
- This comparison does not establish production readiness or justify threshold changes.

## 7. Stage decision

Stage 3 is complete. The corrected comparison is recorded for the Chapter 8 validation trail. No model, proxy, threshold, feature, or database changes were made.

The next planned activity is **Chapter 8 → Part 4 → Stage 0 — Review limitations**.
