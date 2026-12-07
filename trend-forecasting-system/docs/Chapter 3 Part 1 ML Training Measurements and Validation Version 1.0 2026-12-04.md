# Chapter 3 — Part 1

## ML Training Measurements and Validation Requirements

**Version:** 1.0  
**Date:** 2026-12-04  
**Status:** Active technical documentation

## 1. Purpose

This document defines the measurements that must be recorded when training and validating the SS2025 editorial, retail, or future outcome-based machine-learning models.

The measurements distinguish:

1. training-data measurements;
2. model-training measurements;
3. holdout-validation measurements; and
4. model-lineage measurements.

## 2. Required training measurements

Every model-training run must record:

| Measurement | Purpose |
|---|---|
| Training row count | Documents the size of the modeling sample |
| Positive-label count | Documents the number of `1` outcomes |
| Negative-label count | Documents the number of `0` outcomes |
| NULL/excluded count | Documents rows not used for training |
| Target name | Identifies the outcome being predicted |
| Target policy version | Identifies how labels were created |
| Feature run ID | Links training to one engineered-feature run |
| Feature window | Confirms the pre-forecast input period |
| Outcome window | Confirms the post-forecast label period |
| Feature columns | Identifies the exact predictors used |
| NBS reference version | Preserves color-standard lineage |
| Model type and version | Identifies the estimator and implementation |
| Hyperparameters | Supports reproducibility |
| Random seed | Supports repeatable results |
| Artifact path | Identifies the saved model artifact |

## 3. Required classification measurements

When a valid holdout or cross-validation design exists, record:

| Metric | Interpretation |
|---|---|
| Accuracy | Overall share of correct predictions |
| Precision | Reliability of positive predictions |
| Recall | Share of actual positives detected |
| F1 score | Harmonic balance of precision and recall |
| ROC-AUC | Ranking discrimination across thresholds |
| PR-AUC | Positive-class performance, especially with imbalance |
| Confusion matrix | Counts true positives, true negatives, false positives, and false negatives |
| Balanced accuracy | Class-balanced correctness |
| Calibration | Whether predicted probabilities reflect observed frequencies |

Metrics must identify whether they were calculated on training data, validation data, cross-validation folds, or a final holdout.

## 4. Feature and explainability measurements

The run should also retain:

- feature importance values;
- feature missingness or zero-fill rates;
- signal coverage by source;
- social and Google Trends availability;
- NBS color coverage;
- class distribution by season; and
- any excluded or unresolved records.

Feature importance is descriptive. It is not a causal effect and must not be interpreted as proof that a signal causes adoption or editorial coverage.

## 5. Current SS2025 retail model record

| Measurement | Current result |
|---|---|
| Target | `retail_adoption_label` |
| Training rows | 80 |
| Positive labels | 40 |
| Negative labels | 40 |
| NULL labels used | 0 |
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Feature window | 2024-08-01 through 2024-11-30 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Model version | `model4_rf_retail_adoption_v1` |
| Artifact | `artifacts/trend_model_retail_ss2025_20261204.joblib` |
| Holdout design | None; one season only |
| F1 | Not available |
| ROC-AUC | Not available |
| PR-AUC | Not available |
| Holdout confusion matrix | Not available |

## 6. Why current performance metrics are unavailable

The current dataset contains only SS2025. A time-based holdout requires at least one earlier season for training and a later season for testing.

Therefore, the current model artifact is a research artifact. In-sample metrics would overstate performance and are not treated as validation evidence.

## 7. Future multi-season measurements

When earlier seasons are available:

1. train on earlier season(s);
2. hold out the later season;
3. calculate the classification metrics listed above;
4. report metrics separately for editorial and retail targets;
5. compare against the proxy baseline;
6. report signal coverage and class balance by season; and
7. preserve the model, feature, target, and NBS versions.

## 8. Measurement boundaries

- Retail labels measure assortment adoption presence, not sales demand.
- Editorial labels measure presence in the approved article universe, not universal editorial attention.
- Google Trends metrics are limited by sparse current coverage.
- Feature importance does not establish causality.
- A one-season model cannot demonstrate temporal generalization.

## 9. Traceability

- Retail model training report: `files/ch3_part1_stage1_ss2025_retail_model_training_20261204.md`
- Retail artifact: `artifacts/trend_model_retail_ss2025_20261204.joblib`
- Editorial model artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`
- Proxy artifact: `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`
- Training code: `train_trend_model.py`

### Revision notation — 2026-12-04

Defined the required ML training and validation measurements and recorded the current SS2025 availability limitations.
