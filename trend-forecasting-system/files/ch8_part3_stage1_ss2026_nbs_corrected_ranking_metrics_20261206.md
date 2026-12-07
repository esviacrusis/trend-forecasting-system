# Chapter 8 → Part 3 → Stage 1 — SS2026 NBS-Corrected Ranking Metrics

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — corrected canonical-NBS ranking metrics  
**Execution type:** Read-only metric calculation  
**Database writes:** None  
**Model retraining:** None

## 1. Evaluation input

The calculation used:

```text
files/ch8_part2_stage3_ss2026_editorial_nbs_metric_eligible_20261206.csv
```

This is the corrected metric-eligible set produced after matching the editorial source to the database canonical color dimension through NBS identity. Conflicting canonical groups and groups without an SS2026 prediction were excluded under the approved policy.

| Item | Count |
|---|---:|
| Eligible canonical NBS color rows | 63 |
| Editorial positives | 21 |
| Editorial negatives | 42 |
| Positive prevalence | 33.33% |
| Probability threshold used for binary prediction | 0.50 |

## 2. Ranking and probability metrics

The metrics below use the continuous `probability_high_impact` value rather than only the binary prediction. This allows the model's ranking of colors to be evaluated even though no probability reached the 0.50 prediction threshold.

| Metric | Result |
|---|---:|
| ROC-AUC | 0.494898 |
| PR-AUC / Average Precision | 0.456097 |
| Brier score | 0.262241 |
| Probability minimum | 0.047826 |
| Probability maximum | 0.451514 |
| Probability average | 0.119781 |

## 3. Threshold results at 0.50

All 63 rows were predicted negative at the current threshold.

| Metric | Result |
|---|---:|
| Precision | 0.00% |
| Recall | 0.00% |
| F1 | 0.000000 |
| Predicted positives | 0 |
| Predicted negatives | 63 |

## 4. Ranking-only view

| Ranking measure | Result |
|---|---:|
| Top-7 precision | 57.14% — 4 of 7 were editorial positives |
| Top-10 precision | 50.00% — 5 of 10 were editorial positives |

Highest-ranked rows by model probability were:

| Rank | Canonical color | Actual editorial label | Probability |
|---:|---|---:|---:|
| 1 | White | 1 | 0.451514 |
| 2 | Brownish pink | 1 | 0.295733 |
| 3 | Strong reddish purple | 1 | 0.266495 |
| 4 | Dark grayish purple | 0 | 0.201763 |
| 5 | Moderate green | 0 | 0.192637 |
| 6 | Strong violet | 1 | 0.191595 |
| 7 | Brilliant yellowish green | 0 | 0.175753 |

## 5. Interpretation

ROC-AUC of approximately 0.495 is effectively random ranking on this small corrected evaluation set. PR-AUC of approximately 0.456 is above the positive prevalence baseline of 0.333, but it is not sufficient by itself to establish reliable forecasting performance. The top-7 and top-10 results show that the continuous probabilities contain limited descriptive ranking information, even though the default 0.50 threshold produces no positive predictions.

These are post-forecast descriptive validation results. They do not authorize changing the production threshold, retraining the model, or treating the current model as validated for deployment.

## 6. Coverage and validity limitations

This calculation covers 63 of the 98 canonical NBS groups represented in the SS2026 editorial source:

- 22 canonical groups were excluded because their source articles contained conflicting labels;
- 13 canonical groups had no matching SS2026 prediction row;
- the evaluation uses one season and a small, coverage-limited outcome set;
- this is not a true time-based holdout training evaluation.

## 7. Stage decision

Stage 1 is complete. The corrected ranking results are recorded for the Chapter 8 validation trail. Continue to the next approved Chapter 8 stage for interpretation and sign-off; do not retrain or alter thresholds based on this result alone.
