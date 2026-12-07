# SS2026 Model Improvement Final Report
## Scientific interpretation and recommended next steps

**Date:** 2026-12-06  
**Evaluation status:** `validated_for_descriptive_review`  
**Prediction run:** `674dbba9-0931-49ec-8617-7460703f76e7`  
**Feature run:** `83204b96-7128-4dc4-9c58-89a923f6488e`

## Executive conclusion

The current SS2026 Random Forest provides limited descriptive ranking information but does not demonstrate reliable positive-class classification. On the corrected canonical-NBS evaluation set, it predicted every color as negative at the 0.50 threshold. Its accuracy was 66.67%, but this exactly matched the majority-negative baseline. Positive recall and F1 were both zero.

The appropriate scientific conclusion is not that the model is useless, nor that it is production-ready. The evidence supports a controlled improvement program: increase temporal and signal coverage, strengthen outcome-label governance, and evaluate models using a true time-based holdout.

## Figure 1 — Current forecasting and validation relationship

```mermaid
flowchart LR
    A[Runway images<br/>pre-forecast X] --> F[Engineered features]
    B[Instagram and X<br/>pre-forecast X] --> F
    C[Google Trends<br/>pre-forecast X] --> F
    F --> M[Random Forest]
    M --> P[SS2026 prediction probabilities]
    D[Editorial articles<br/>post-forecast Y] --> V[Canonical NBS validation]
    P --> V
    V --> R[Descriptive validation result]
    E[Retail adoption<br/>separate outcome evidence] -. unavailable for SS2026 .-> V
```

The model must learn only from pre-forecast signals. Editorial and retail evidence are post-forecast outcomes and must not be inserted into the feature vector for the same season being evaluated.

## Observed SS2026 results

| Measure | Result | Scientific interpretation |
|---|---:|---|
| Eligible canonical-NBS groups | 63 | Coverage-limited evaluation set |
| Editorial positives / negatives | 21 / 42 | Both classes are present |
| True negatives | 42 | All actual negatives were classified correctly |
| False positives | 0 | No positive predictions were made |
| False negatives | 21 | All editorial positives were missed |
| True positives | 0 | No positive prediction at threshold 0.50 |
| Accuracy | 66.67% | Equal to majority-negative baseline |
| Positive recall | 0% | No editorial positives detected |
| F1 | 0 | No useful positive-class classification |
| ROC-AUC | 0.494898 | Approximately random overall ranking |
| PR-AUC | 0.456097 | Limited ranking signal above 33.33% prevalence baseline |
| Top-7 precision | 57.14% | 4 of the 7 highest-ranked colors were positive |
| Top-10 precision | 50.00% | 5 of the 10 highest-ranked colors were positive |

### Figure 2 — Corrected confusion matrix

```text
                         Predicted
                    Negative     Positive
Actual Negative        42            0
Actual Positive        21            0
```

The apparent accuracy is explained by class distribution. Predicting every observation as negative yields `42 / 63 = 66.67%`; therefore accuracy alone is not evidence of useful forecasting.

## Main scientific limitations

1. **Limited evaluation coverage.** Only 63 of 98 canonical NBS groups were eligible. Twenty-two groups had conflicting editorial labels, and thirteen had no matching SS2026 prediction.
2. **Sparse explanatory signals.** Google Trends average-index values were NULL for 224 of 236 feature rows, and 161 rows had an unknown adoption curve.
3. **Single-season evidence.** One season cannot establish temporal generalization or production stability.
4. **Threshold behavior.** The highest probability was below 0.50, so the default threshold generated no positive predictions.
5. **Outcome separation.** SS2026 editorial outcomes are suitable for evaluation, but not for adding to the same season’s pre-forecast feature vector.

## Five recommendations for improving the model

### 1. Build a multi-season training and holdout design

Add approved seasons to the training data and reserve the newest complete season as an untouched, time-based holdout. This estimates temporal generalization more realistically than a random split because fashion signals and consumer response can drift across seasons.

**Required evidence:** season-level row counts, label counts, date windows, feature-run IDs, and a frozen holdout run.

### 2. Improve signal completeness and missingness treatment

Increase social and Google Trends coverage inside each feature window. Distinguish three states explicitly: observed zero, unavailable observation, and not-applicable observation. Imputing missing trends as zero can create systematic measurement bias and may cause the model to interpret missing data as weak demand.

**Required evidence:** per-feature missingness rates, source coverage by season, and an imputation policy validated on the training partition only.

### 3. Govern NBS identity and label construction before fitting

Use canonical NBS identity as the cross-source key, retain source color terms, and exclude conflicting or unresolved mappings from binary training. A label should be negative only after the approved article or retailer coverage is complete; absence caused by missing coverage must remain NULL.

**Required evidence:** mapping status, source references, label provenance, conflict counts, and a reproducible eligible-row extract.

### 4. Compare models and optimize thresholds without using the final holdout

Evaluate logistic regression, decision tree, and random forest on a training/validation design. Use F1, precision, recall, ROC-AUC, PR-AUC, calibration, and confusion matrices. Select any operating threshold on the validation partition, then freeze it before scoring the final time-based holdout.

**Required evidence:** model parameters, feature list, training/validation metrics, calibration plot, threshold-selection rule, and saved artifacts.

### 5. Use ranking and probability calibration as first-class objectives

Because the current use case ranks candidate colors, evaluate Top-K precision and recall alongside binary classification. Calibrate probabilities where appropriate, and compare against majority, proxy, and simple runway-only baselines. A model should be considered useful only if it consistently outperforms these baselines on unseen seasons.

**Required evidence:** Top-K metrics, calibration metrics, baseline comparisons, confidence intervals where feasible, and repeated or multi-season holdout results.

## Figure 3 — Recommended improvement sequence

```mermaid
flowchart TD
    S0[Inventory seasons and sources] --> S1[Validate NBS identity and labels]
    S1 --> S2[Separate pre-forecast X from post-forecast Y]
    S2 --> S3[Build multi-season candidate training set]
    S3 --> S4[Check leakage, missingness, and class balance]
    S4 --> S5[Train candidate models on training data]
    S5 --> S6[Select threshold on validation data]
    S6 --> S7[Freeze model and threshold]
    S7 --> S8[Evaluate newest season as time holdout]
    S8 --> S9[Deployment or research-only decision]
```

## Final recommendation

Do not change the current threshold or retrain on SS2026 outcomes solely because the current model missed the editorial-positive class. Instead, treat SS2026 as a diagnostic season, expand the training evidence across seasons, improve signal completeness, govern NBS labels, and reserve a later season for true out-of-time validation.

The current model result is therefore best reported as:

```text
Descriptive post-forecast validation completed; production classification not established.
```
