# Stage 5 Proxy Evaluation Against Separate Outcomes

**Execution date:** 2026-12-02  
**Feature run:** `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`  
**Proxy artifact:** `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`  
**Status:** Complete; evaluation output only

## Purpose

Evaluate the existing proxy model separately against editorial ground truth and retail adoption outcomes. The proxy remains a baseline ranking model; this stage does not retrain it on outcome labels and does not create a combined target.

## Prediction summary

| Measure | Result |
|---|---:|
| Feature rows scored | 80 |
| Proxy-positive predictions at probability >= 0.5 | 24 |
| Proxy-negative predictions | 56 |
| Editorial/retail rows with both labels | 4 |
| Agreement among rows with both labels | 4 of 4 |

## Separate outcome evaluation

| Outcome | Labeled rows | Actual positives | Predicted positives | Positive overlap | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Editorial | 5 | 5 | 1 | 1 | 1.0 | 0.2 |
| Retail | 40 | 40 | 15 | 15 | 1.0 | 0.375 |

## Interpretation

- Both evaluations use only rows with the corresponding non-null outcome label.
- The editorial evaluation has only 5 positive rows; it cannot estimate negative-class performance.
- The retail evaluation has 40 provisional positive-presence rows and no approved negatives; it cannot establish commercial demand performance.
- Editorial and retail are evaluated independently. Their labels were not copied into `engineered_features` and were not merged into `high_impact`.
- Any precision/recall values are descriptive overlap measures for the current partial sample, not validated model performance estimates.

## Data-coverage findings

- The Stage 3 dataset contains 80 feature rows.
- 41 rows have at least one outcome; 39 rows have neither outcome.
- The four rows with both outcomes are all positive in both sources, so agreement is positive-only.
- False negatives can be counted for the observed positive rows, but true negatives, specificity, and false-positive rate cannot be estimated until negative outcome coverage is approved and available.

## Boundary confirmation

- No database writes were performed.
- No model retraining occurred.
- No combined outcome label was created.
- The proxy artifact remains the current baseline for comparison.

Next stage: Stage 6 outcome-label policy decision.
