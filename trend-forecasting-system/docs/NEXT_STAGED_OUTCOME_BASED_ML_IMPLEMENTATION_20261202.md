# Next Staged Outcome-Based Machine-Learning Implementation

**Document date:** 2026-12-02  
**Status:** Staging plan for confirmation  
**Scope:** Transition from the completed proxy baseline to supervised machine learning using governed editorial and retail outcomes

## 1. Purpose

This document defines the next controlled workflow after completion of the outcome-validation integration stages.

The current proxy model has already been run and will be preserved as a baseline. It will not be rerun unless the engineered features or season scope changes.

The next objective is to create a governed outcome-based machine-learning dataset and train a supervised model only after label coverage and negative-label policy are approved.

## 2. Current baseline

| Item | Current state |
|---|---|
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Feature rows | 80, Spring 2025 |
| Feature window | 2024-08-01 through 2024-11-30 |
| Outcome window | 2025-01-01 through 2025-07-31 |
| Proxy artifact | `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib` |
| Proxy role | Baseline comparison only |
| Editorial outcomes | 5 positive labels |
| Retail outcomes | 40 provisional positive-presence labels |
| Combined target | Not created |
| Negative labels | Not approved or available |

## 3. Data-boundary rule

```text
Vogue + social + Google Trends
        ↓
engineered_features = X

Editorial + retail validation
        ↓
governed outcome labels = Y

X + approved Y
        ↓
supervised machine-learning model
```

Editorial and retail outcomes must not be copied into the pre-forecast `engineered_features` table. They are joined in a separate training/evaluation dataset after the feature run is frozen.

## 4. Staging process

### Stage 0 — Confirm scope and baseline freeze

Actions:

- confirm the target feature run;
- confirm that the proxy artifact is the comparison baseline;
- confirm that `engineered_features` will not be rebuilt at this stage;
- confirm editorial and retail outcome windows; and
- confirm that no combined target will be created yet.

Expected output:

```text
stage0output_outcome_ml_scope_freeze_20261202.md
```

Confirmation gate: approve the scope before outcome-label work continues.

### Stage 1 — Expand and audit editorial outcomes

Actions:

- review available editorial articles and confirmed color mappings;
- retain NBS color IDs and article evidence;
- identify confirmed positives, insufficient evidence, and unresolved mappings;
- verify outcome dates are within January 1–July 31, 2025; and
- do not convert insufficient evidence into negative labels.

Expected outputs:

```text
stage1output_outcome_ml_editorial_audit_20261202.csv
stage1output_outcome_ml_editorial_audit_20261202.md
```

Confirmation gate: approve which editorial observations qualify as positive labels.

### Stage 2 — Complete and audit retail outcomes

Actions:

- validate retail rows against the NBS canonical color dimension;
- verify the January 1–July 31, 2025 outcome window;
- reconcile product, retailer, and observation counts;
- distinguish market presence from sales demand; and
- identify whether a defensible retail negative rule can be supported.

Expected outputs:

```text
stage2output_outcome_ml_retail_audit_20261202.csv
stage2output_outcome_ml_retail_audit_20261202.md
```

Confirmation gate: approve the retail label definition and whether negative labels are supportable.

### Stage 3 — Approve the negative-label policy

Actions:

- define what constitutes a confirmed negative;
- distinguish “not observed” from “confirmed not adopted”;
- specify minimum source coverage and observation requirements;
- document exclusions and unresolved cases; and
- version the policy.

Possible policy outcomes:

```text
positive_only_for_validation
positive_and_negative_with_coverage_rule
defer_negative_labels
```

Expected output:

```text
stage3output_outcome_ml_negative_label_policy_20261202.md
```

Confirmation gate: explicit approval is required before any `0` labels are created.

### Stage 4 — Build the governed Y dataset

Actions:

- freeze the existing engineered-feature run;
- join editorial and retail outcomes by the approved color/season/year grain;
- preserve separate fields:

```text
editorial_label
retail_adoption_label
```

- include outcome windows, source run IDs, mapping versions, and label methods;
- retain only approved labels for supervised training; and
- keep unlabeled rows available for coverage reporting but exclude them from training.

Expected outputs:

```text
stage4output_governed_outcome_training_dataset_20261202.csv
stage4output_governed_outcome_training_dataset_20261202.md
```

Confirmation gate: approve the final training rows and label counts.

### Stage 5 — Choose the first supervised target

Actions:

- choose one initial target: editorial-only or retail-only;
- defer combined editorial/retail labeling unless coverage supports it;
- document the target definition and version;
- confirm class balance; and
- confirm that the target is post-forecast and leakage-controlled.

Recommended first target:

```text
editorial_label or retail_adoption_label as a separate model,
not a combined target
```

Expected output:

```text
stage5output_supervised_target_decision_20261202.md
```

Confirmation gate: approve the target before changing the training code.

### Stage 6 — Implement outcome-based training mode

Actions:

- add an explicit target-selection option to the training workflow;
- keep the current proxy path unchanged for reproducibility;
- train only on rows with approved non-null target labels;
- preserve feature run ID, target name, target version, and outcome run IDs;
- prevent outcome columns from entering the feature matrix; and
- persist the model artifact with target-policy metadata.

Expected code/output changes:

```text
train_trend_model.py
outcome-based model artifact
stage6output_supervised_training_run_20261202.md
```

Confirmation gate: approve the code change before the supervised model is run.

### Stage 7 — Time-aware model evaluation

Actions:

- use a time-separated validation design when more than one season is available;
- report precision, recall, F1, ROC-AUC where class coverage permits;
- report coverage separately from model performance;
- compare the supervised model with the preserved proxy baseline; and
- document limitations caused by sample size or class imbalance.

Expected output:

```text
stage7output_supervised_model_evaluation_20261202.md
```

Confirmation gate: approve whether the model is suitable for research use or requires more data.

### Stage 8 — Finalize production/research handoff

Actions:

- version the approved model and label policy;
- record feature and outcome run IDs;
- preserve the proxy artifact for benchmark comparison;
- document the training dataset and exclusions; and
- distinguish research execution from future production deployment.

Expected output:

```text
stage8output_outcome_model_handoff_20261202.md
```

Confirmation gate: approve the final handoff.

## 5. What will not happen automatically

- The proxy will not be rerun without a feature or scope change.
- `build_engineered_features.py` will not be rerun merely because outcomes were added.
- Editorial and retail outcomes will not be inserted into `engineered_features`.
- Missing outcomes will not become negative labels automatically.
- A combined `validated_high_impact_label` will not be created without an approved policy.
- A model will not be called production-ready based on positive-only coverage.

## 6. Immediate next stage

Begin with **Stage 0 — Confirm scope and baseline freeze**. No model training or database changes occur in Stage 0.

## 7. Traceability

- Outcome integration stages: `docs/OUTCOME_VALIDATION_INTEGRATION_STAGING_FOR_CONFIRMATION_20261202.md`
- Stage 6 policy decision: `files/stage6output_outcome_label_policy_decision_20261202.md`
- Proxy specification: `docs/OUTCOME_LABELS_PROXY_EDITORIAL_RETAIL_SPEC_20261201.md`
- Feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Proxy artifact: `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`
