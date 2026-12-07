# Editorial Ground Truth, Retail Outcomes, and ML Architecture

## 1. Document purpose

This document reconciles the proposed fashion color forecasting architecture with the current repository implementation and live database state.

It explicitly separates:

1. **AS-IS** — what the code and database currently implement;
2. **TO-BE** — the recommended supervised-learning architecture; and
3. **Migration trail** — the changes required to move from the current proxy-label model to outcome-based training.

This document does not claim that the TO-BE architecture is already implemented.

### Revision notation — 2026-11-30 23:08:41 PST

This architecture document will be further revised to reconcile the implementation with the corrected editorial-ground-truth-first staging sequence. The intended clarification is that editorial evidence and the `editorial_label` target may be prepared independently before feature engineering, while final database insertion remains dependent on a valid `engineered_features.feature_id` because of the current foreign-key design. This notation records planned revision only; it does not claim that the TO-BE behavior is implemented.

## 2. Validation evidence

### Code evidence

| Evidence | Current behavior |
|---|---|
| `train_trend_model.py` | Creates a proxy label from a composite feature score. |
| `model_pipeline_common.py` | Defines the ML feature columns loaded from `engineered_features`. |
| `build_engineered_features.py` | Builds features from runway, platform, and trends signals. |
| `build_editorial_ground_truth.py` | Loads editorial evidence and writes `editorial_label` values. |
| `buildtest_model_report.py` | Joins `engineered_features` to `editorial_ground_truth` for supervised reporting. |
| `build_model_predictions.py` | Scores engineered features using a trained artifact and writes predictions. |

### Live database evidence as of 2026-11-30

| Table | Row count | Interpretation |
|---|---:|---|
| `retail_products` | 212,047 | Retail source data exists. |
| `retail_product_colors` | 181,721 | Retail color observations exist. |
| `editorial_ground_truth` | 0 | No editorial target labels are currently loaded. |
| `engineered_features` | 0 | Feature-generation step has not yet been run for the current official data. |
| `model_predictions` | 0 | No database predictions have been generated. |

## 3. AS-IS implementation

### 3.1 Current feature flow

The implemented feature flow is:

```text
runway_color_presence
        ↓
platform_color_signal
        ↓
engineered_features
        ↑
trends_signal
```

`build_engineered_features.py` derives runway season/year context from `shows` and `runway_color_presence`, reads platform metrics from `platform_color_signal`, and reads Google Trends metrics from `trends_signal`.

### 3.2 Current model target

The main training module is `train_trend_model.py`. It currently creates:

```text
proxy_score
is_high_impact = top 30 percent of proxy_score
```

The proxy uses runway prominence, runway look count, platform coverage, social engagement, velocity, persistence, and Google Trends metrics.

Therefore, the current training path is:

```text
engineered_features
        ↓
composite proxy score
        ↓
proxy label: is_high_impact
        ↓
Random Forest training
```

The current production model is a Random Forest. Logistic Regression is used as a benchmark. The main training module does not currently implement XGBoost or SHAP explanations.

### 3.3 Current editorial implementation

`build_editorial_ground_truth.py` loads editorial article evidence and writes rows containing:

```text
feature_id
editorial_label
label_source
label_method
notes
annotated_at
```

The code can write `editorial_label = 1` for matched editorial evidence and can optionally backfill `editorial_label = 0` where no matching evidence was found.

Important limitation: a missing editorial match is not automatically a valid negative outcome unless editorial coverage and the outcome window are sufficiently complete.

### 3.4 Current retail implementation

Retail source data is present in:

```text
retail_products
retail_product_colors
```

The current retail tables do not yet form a supervised target-label pipeline. `retail_product_colors` currently contains product-level color text, but the live structure does not yet provide a complete NBS-mapped, time-valid outcome observation model.

Retail data is therefore available as a source, but it is not currently used by `train_trend_model.py` to create the training target.

## 4. Proposed TO-BE architecture

The recommended supervised-learning design is:

```text
Pre-forecast input window
    ├─ runway_color_presence
    ├─ social_posts
    ├─ social_post_extractions
    ├─ social_post_metrics
    └─ google_trends_timeseries / trends_signal
              ↓
      engineered_features (X)
              ↓
       model training
              ↓
       model_predictions
              ↓
Post-forecast outcome window
    ├─ editorial_ground_truth
    └─ retail outcome observations
              ↓
       evaluation and validation
```

### 4.1 Input features `X`

`engineered_features` should contain only information available at or before the forecast cutoff, including:

- runway prominence and look coverage;
- social post/extraction and engagement signals;
- Google Trends interest and movement signals;
- season, year, feature window, and forecast cutoff metadata.

Post-cutoff editorial and retail evidence must not be used in these feature rows.

### 4.2 Target `Y`

The TO-BE target should be an outcome label derived from a governed outcome window:

```text
editorial_label = 1
```

only when the evidence rules confirm meaningful post-forecast adoption.

Potential target designs:

1. **Editorial-only target** — editorial evidence is the primary label source.
2. **Retail-only target** — retail assortment/adoption is the primary label source.
3. **Composite target** — editorial and retail evidence must satisfy an explicit rule, such as editorial confirmation plus retail presence.

The chosen rule must be versioned and recorded in `label_method`.

### 4.3 Retail role

Retail data should be treated as a downstream demand or adoption proxy unless actual sales transactions become available.

Retail observations should be mapped to:

- NBS color ID;
- retailer;
- product ID;
- observation date;
- availability status;
- source run;
- product/category context.

Retail evidence can either validate editorial labels or contribute to a composite target, but it must not leak into pre-forecast features when observed after the cutoff.

## 5. Recommended changes

### Priority 1 — Run the current signal and feature pipeline

Before changing model targets:

1. Build `platform_color_signal` from social posts, extractions, and metrics.
2. Build `engineered_features` from official runway, social, and Google Trends signals.
3. Validate feature coverage, missingness, season/year, and input windows.
4. Record the current model as a proxy-label baseline.

### Priority 2 — Make editorial labels time-valid

Update the editorial import process so each label has:

```text
feature_id
editorial_label
label_source
label_method
outcome_window_start
outcome_window_end
forecast_cutoff
annotated_at
mapping/reference versions
```

The label process must distinguish:

- confirmed positive evidence;
- confirmed negative evidence;
- no evidence collected;
- unresolved or insufficient coverage.

Do not automatically convert “no article found” into `0` without a coverage rule.

### Priority 3 — Normalize retail outcomes

Extend the retail observation process so every color observation has:

```text
product_id
retailer
observed_at
color_text
color_id
NBS mapping status/confidence
availability_status
source_run_id
```

Then aggregate retail evidence to the same feature grain:

```text
NBS color + season + year + outcome window
```

### Priority 4 — Add an outcome-based training path

Create a separate training mode that:

1. joins `engineered_features` to valid `editorial_ground_truth` rows;
2. excludes features with post-cutoff leakage;
3. trains against the observed `editorial_label` or governed composite label;
4. performs time-based validation;
5. records target definition and outcome-window versions in the model artifact.

The proxy-label training path should remain available as a baseline until the outcome target has adequate coverage.

### Priority 5 — Add retail/editorial evaluation

After predictions are generated, evaluate:

- precision and recall for editorial adoption;
- ROC-AUC or PR-AUC where class balance permits;
- retail adoption agreement;
- performance by season, year, NBS level, and data coverage;
- results with and without the retail component.

## 6. Leakage-control contract

For each forecasted season, define three separate periods:

```text
input window
forecast cutoff
outcome window
```

Rules:

- Runway, social, and Google Trends data after the cutoff must not enter `engineered_features`.
- Editorial and retail data after the cutoff are outcomes, not inputs.
- Outcome labels must be joined to features only after the feature window is frozen.
- Backtesting must use historical cutoffs rather than current-date availability.

## 7. Traceability matrix

| Concept | AS-IS | TO-BE | Evidence / change |
|---|---|---|---|
| ML inputs | `engineered_features` | Same, with strict cutoff controls | `build_engineered_features.py` |
| ML target | Proxy top-30% label | Governed editorial/retail outcome label | `train_trend_model.py` vs `editorial_ground_truth` |
| Editorial data | Import path exists; table empty | Time-valid outcome labels | `build_editorial_ground_truth.py` |
| Retail data | 212,047 products and 181,721 color rows | NBS-mapped dated outcome observations | Retail schema enhancement |
| Training model | Random Forest plus Logistic Regression benchmark | Add supervised outcome mode; XGBoost/SHAP only if implemented | `train_trend_model.py` |
| Predictions | Code exists; table empty | Compare to later editorial/retail outcomes | `build_model_predictions.py` |
| NBS taxonomy | Canonical color dimension aligned | Preserve color ID relationship in all outcomes | `color_canonical` |

## 8. Validation checklist

Before calling the TO-BE model outcome-valid, confirm:

- `engineered_features` contains only pre-cutoff information.
- Every target row links to one feature row.
- Editorial labels have documented outcome windows.
- Retail observations have observation dates.
- NBS mapping is complete or explicitly marked unresolved.
- Negative labels represent confirmed non-adoption or adequate observation coverage.
- No post-cutoff fields appear in the feature vector.
- The model artifact records the target definition, feature version, mapping version, and cutoff policy.
- Evaluation is performed on a time-separated holdout.

## 9. Change trail

| Date | Change | Status |
|---|---|---|
| 2026-11-30 | Reconciled proposed architecture with repository code and live table counts. | Completed |
| 2026-11-30 | Confirmed current training uses a proxy label rather than `editorial_ground_truth`. | Completed |
| 2026-11-30 | Confirmed editorial ground-truth table is empty. | Completed |
| 2026-11-30 | Confirmed retail source tables are populated but are not wired into target creation. | Completed |
| 2026-11-30 | Documented TO-BE outcome-based training and leakage controls. | Completed |
| Future | Define and approve editorial/retail composite-label policy. | Pending decision |
| Future | Implement outcome-based training mode. | Pending implementation |
| Future | Validate model against time-separated editorial and retail outcomes. | Pending data and implementation |

## 10. Final decision

The supplied architecture is valid as the TO-BE design, with these corrections:

1. It must not be described as the current training implementation.
2. The current model uses a composite proxy label.
3. Editorial ground truth is available as a future supervised target, but the table is currently empty.
4. Retail data exists, but it is not yet a time-valid outcome-label pipeline.
5. XGBoost and SHAP should not be documented as implemented until corresponding code is added.

The recommended migration path is to preserve the current proxy model as a baseline, then add an explicit outcome-based training path after editorial and retail label governance is complete.

## 11. Transition update — 2026-12-01

The current implementation now has a completed Trends-enabled engineered-feature run:

```text
engineered_features run: bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
rows: 80
feature window: 2024-08-01 through 2024-11-30
```

The proxy model remains the AS-IS baseline. It produced 24 high-impact proxy labels and 56 non-high-impact labels for this run. This result is not editorial or retail validation.

The TO-BE output-Y design is now explicitly documented as:

```text
engineered_features = X
editorial_ground_truth = editorial outcome evidence
retail product observations = retail outcome evidence
editorial_label + retail_adoption_label = separate outcome fields
```

Editorial and retail outcomes are joined to `engineered_features` only in a training/evaluation dataset after the pre-forecast feature window is frozen. They are not added as same-forecast input columns. A combined `validated_high_impact_label` remains pending an approved editorial/retail policy.

See `docs/OUTCOME_LABELS_PROXY_EDITORIAL_RETAIL_SPEC_20261201.md` for the detailed label contract, migration sequence, and leakage controls.

### Revision notation — 2026-12-01 22:00 PST

This document was updated to preserve the proxy baseline while documenting editorial ground truth and retail adoption as the outcome-side Y framework. No model behavior was changed by this documentation update.
