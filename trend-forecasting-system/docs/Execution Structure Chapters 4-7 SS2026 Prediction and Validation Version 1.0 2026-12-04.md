# EXECUTION STRUCTURE — CHAPTERS 4–7

## SS2026 Prediction, Outcome Validation, and Multi-Season Evaluation

**Version:** 1.0  
**Date:** 2026-12-04  
**Status:** Finalized execution structure; no stages executed

## 1. Purpose and operating principle

This document establishes the execution structure for producing and validating SS2026 forecasts after Chapters 1–3. It preserves the project’s separation between pre-forecast model inputs (`X`) and post-forecast outcomes (`Y`).

```text
SS2026 Vogue/runway + Instagram + Google Trends
        → engineered_features = X
        → SS2026 model prediction
        → SS2026 editorial evidence = active Y validation
        → retail validation = deferred until data is available
```

SS2026 editorial validation is available. An SS2026 retail outcome dataset is not currently available. Therefore, the active SS2026 outcome path is editorial validation only. Instagram and Google Trends may be used as `X` only for observations available before the cutoff. Runway/Vogue data is also required to construct the season’s color universe and runway features.

The SS2025-trained retail model may still produce provisional SS2026 scores if its feature schema is compatible, but those scores cannot be validated for retail adoption and must not be presented as evidence of SS2026 retail performance. No combined editorial-plus-retail outcome is created for SS2026.

## 2. Chapter roadmap

| Chapter | Name | Primary result |
|---|---|---|
| Chapter 4 | SS2026 Prediction Input Readiness | Leakage-controlled, NBS-aligned SS2026 `engineered_features` run |
| Chapter 5 | SS2026 Forecast Generation and Persistence | Target-specific SS2026 predictions in `model_predictions` and an auditable forecast report |
| Chapter 6 | SS2026 Outcome Validation and Model Evaluation | Editorial outcome join and out-of-time performance measurements; retail deferred |
| Chapter 7 | Multi-Season Model Evaluation and Governance | Cross-season comparison, retraining decision, and production-readiness recommendations |

Each Part starts at Stage 0. Stage numbers do not continue across Parts or Chapters.

---

# CHAPTER 4

## SS2026 Prediction Input Readiness

### 4.1 Objective

Prepare a frozen SS2026 input dataset containing only information available by the approved forecast cutoff. The intended output is a versioned `engineered_features` run suitable for scoring with the existing SS2025-trained model artifacts.

### 4.2 Expected input sources

| Source | SS2026 role | Timing rule |
|---|---|---|
| Vogue/runway | Runway color universe and prominence | Must be available by the runway/input cutoff |
| Instagram | Pre-forecast social signal | Only posts and extraction observations at or before the cutoff |
| Google Trends | Pre-forecast search signal | Only time-series observations at or before the cutoff |
| Retail | Not available for SS2026 validation | No retail outcome metrics or adoption conclusions can be produced |
| Twitter/X | Optional social signal | If absent, record coverage as unavailable rather than fabricate values |

### Part 1 — SS2026 Scope and Leakage Freeze

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm SS2026 season, year, forecast cutoff, feature-window start/end, and outcome window | Scope freeze |
| Stage 1 | Confirm which records are pre-cutoff inputs and which records are post-cutoff outcomes | Temporal classification register |
| Stage 2 | Confirm that no SS2026 retail dataset is available and that retail is excluded from the active SS2026 outcome path | Retail-deferred decision |
| Stage 3 | Freeze the input-run ID and source lineage | SS2026 input lineage record |

### Part 2 — Source and NBS Readiness

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm the SS2026 Vogue/runway color universe exists and is linked to `shows`, `looks`, and `color_canonical` | Runway readiness decision |
| Stage 1 | Audit Instagram posts, extractions, NBS mappings, and platform signal linkage | Instagram coverage report |
| Stage 2 | Audit Google Trends time-series, NBS mappings, date coverage, and `trends_signal` linkage | Trends coverage report |
| Stage 3 | Record missing Twitter/X or other unavailable sources as limitations | Source-availability register |

### Part 3 — SS2026 Feature Build and Quality Gate

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm feature schema and allowed unique key `(color_id, season, year, feature_window_start, feature_window_end, run_id)` | Feature contract |
| Stage 1 | Run `build_engineered_features.py` for the approved SS2026 window | SS2026 engineered-feature run |
| Stage 2 | Validate row counts, NBS coverage, source coverage, null/zero-fill rates, and run ID | Feature quality report |
| Stage 3 | Approve or reject the frozen SS2026 feature run for scoring | Scoring authorization |

### 4.3 Chapter 4 boundary

Chapter 4 does not generate predictions. It does not use retail adoption as a same-forecast predictor, and it records the absence of SS2026 retail outcomes as a known downstream limitation.

### 4.4 Chapter 4 completion record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part [number and name]
Stage: Stage [number and activity]
Status: [planned / in progress / complete / blocked / paused]
Next action: [next stage requiring confirmation]
```

---

# CHAPTER 5

## SS2026 Forecast Generation and Persistence

### 5.1 Objective

Use the approved SS2025-trained outcome models to score the frozen SS2026 `engineered_features` run. The editorial model is the active SS2026 evaluation path. A retail-model score, if generated, is provisional and unvalidated because no SS2026 retail outcome dataset exists. Every forecast must preserve the model artifact, feature run, NBS reference, target policy, and prediction run ID.

### Part 1 — Model and Scoring Readiness

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Select the editorial model as the active SS2026 evaluation artifact; optionally identify the retail artifact as provisional-only | Model selection decision |
| Stage 1 | Compare artifact feature schema to the SS2026 feature schema | Schema compatibility report |
| Stage 2 | Confirm model version, feature run ID, NBS reference, prediction run ID, and provisional/unvalidated status for any retail score | Prediction lineage record |
| Stage 3 | Approve the scoring command and target scope | Scoring authorization |

### Part 2 — Prediction Generation and Database Persistence

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Run `build_model_predictions.py` against the frozen SS2026 feature run | Prediction output |
| Stage 1 | Review predicted labels, probabilities, and row counts before database write | Pre-ingestion prediction review |
| Stage 2 | Upsert predictions using the approved unique key and `run_id` | `model_predictions` records |
| Stage 3 | Verify idempotency, duplicate handling, and source lineage | Persistence audit |

### Part 3 — Forecast Reporting

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Summarize predicted high-impact colors and probability bands | Forecast summary |
| Stage 1 | Report input coverage and missingness by source | Coverage-aware forecast report |
| Stage 2 | Attach feature importance as descriptive explanation | Explainability appendix |
| Stage 3 | Release the SS2026 forecast as provisional until outcomes are observed | Forecast release record |

### 5.2 Chapter 5 boundary

The SS2026 editorial forecast is not a validated performance result until the editorial outcome review is complete. Any retail-model score is unvalidated because no SS2026 retail outcome dataset is available. Predicted probability is not equivalent to demand intensity, sales, or commercial strength.

### 5.3 Chapter 5 completion record

```text
Chapter: Chapter 5 — SS2026 Forecast Generation and Persistence
Part: Part [number and name]
Stage: Stage [number and activity]
Status: [planned / in progress / complete / blocked / paused]
Next action: [next stage requiring confirmation]
```

---

# CHAPTER 6

## SS2026 Outcome Validation and Model Evaluation

### 6.1 Objective

After the SS2026 editorial outcome window closes, compare the frozen editorial predictions with governed editorial evidence. Retail outcome validation is deferred because no SS2026 retail dataset is available. Retail measures adoption presence when data becomes available; it does not measure demand intensity. Editorial evidence measures coverage within the approved article universe.

### Part 1 — Retail Outcome Validation (Deferred)

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Record that no SS2026 retail outcome dataset is available | Retail-validation deferral record |
| Stage 1 | Preserve any future retail-ingestion requirements and approved NBS/coverage policy | Future retail readiness checklist |
| Stage 2 | Do not calculate SS2026 retail performance metrics or adoption conclusions | Retail evaluation deferred |

### Part 2 — Editorial Outcome Validation

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm SS2026 editorial source universe and outcome window | Editorial scope freeze |
| Stage 1 | Normalize article colors and apply the approved NBS mapping policy | Editorial outcome file |
| Stage 2 | Assign `editorial_label` using complete article review and the approved `0/1/NULL` rules | Editorial labels |
| Stage 3 | Join editorial outcomes to SS2026 predictions | Editorial evaluation dataset |
| Stage 4 | Calculate editorial confusion matrix and classification metrics where labels are sufficient | Editorial evaluation report |

### Part 3 — Out-of-Time Model Measurements

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm SS2025 training and SS2026 testing separation | True temporal holdout decision |
| Stage 1 | Calculate F1, ROC-AUC, PR-AUC, accuracy, precision, recall, balanced accuracy, and calibration for the editorial target where labels are sufficient | Editorial out-of-time metrics |
| Stage 2 | Record the editorial confusion matrix; mark retail metrics and retail confusion matrix as unavailable | Target-specific error analysis |
| Stage 3 | Compare editorial performance against the proxy baseline and document the absence of retail validation | Comparative evaluation |
| Stage 4 | Approve the SS2026 evaluation report | Evaluation sign-off |

### 6.2 Chapter 6 boundary

No metric is calculated as a validated SS2026 result before the relevant editorial outcome window and coverage review are complete. Sparse or unresolved editorial outcomes remain `NULL` or excluded from the applicable metric calculation. Retail performance metrics, retail confusion matrices, and combined editorial-plus-retail outcomes are unavailable until an SS2026 retail dataset is provided and approved.

### 6.3 Chapter 6 completion record

```text
Chapter: Chapter 6 — SS2026 Outcome Validation and Model Evaluation
Part: Part [number and name]
Stage: Stage [number and activity]
Status: [planned / in progress / complete / blocked / paused]
Next action: [next stage requiring confirmation]
```

---

# CHAPTER 7

## Multi-Season Model Evaluation and Governance

### 7.1 Objective

Use the SS2025-to-SS2026 editorial temporal evaluation, together with future seasons, to determine whether the editorial model generalizes. Retail generalization and combined-outcome evaluation remain deferred until a later SS2026 retail dataset is available.

### Part 1 — Cross-Season Comparison

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Assemble season-level feature, editorial target, prediction, and coverage records | Editorial multi-season evaluation set |
| Stage 1 | Compare editorial metrics by season; mark retail comparison unavailable for SS2026 | Season comparison table |
| Stage 2 | Compare signal coverage and feature availability by season | Coverage drift report |
| Stage 3 | Identify unstable colors, sources, or features | Stability findings |

### Part 2 — Retraining Decision

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Review editorial out-of-time performance and class balance | Editorial retraining review |
| Stage 1 | Decide whether SS2026 may be added to the training set | Training inclusion decision |
| Stage 2 | Define the next temporal holdout season | New evaluation design |
| Stage 3 | Approve model version, target policy, and feature contract for retraining | Retraining authorization |

### Part 3 — Governance and Production Readiness

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm lineage, run IDs, unique keys, artifacts, and reproducibility | Governance audit |
| Stage 1 | Review leakage controls, NBS mapping versions, and outcome policies | Risk review |
| Stage 2 | Confirm monitoring requirements for source coverage and drift | Monitoring plan |
| Stage 3 | Decide research-only, pilot, or production status | Deployment recommendation |

### 7.2 Chapter 7 boundary

Chapter 7 does not declare production readiness solely from a strong SS2026 editorial score. Retail-model performance and combined-target readiness cannot be assessed without SS2026 retail outcomes. Production consideration requires repeatable multi-season evidence, stable data coverage, documented target policies, and reproducible model lineage.

### 7.3 Chapter 7 completion record

```text
Chapter: Chapter 7 — Multi-Season Model Evaluation and Governance
Part: Part [number and name]
Stage: Stage [number and activity]
Status: [planned / in progress / complete / blocked / paused]
Next action: [next stage requiring confirmation]
```

## 8. Immediate recommended sequence

The next execution point is **Chapter 4 → Part 1 → Stage 0**. Confirm the SS2026 forecast cutoff, editorial outcome window, and available pre-cutoff input sources. Record SS2026 retail as unavailable for validation. Proceed with editorial prediction and evaluation; defer retail performance and combined-outcome analysis.

## 9. Version history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | Finalized the Chapter 4–7 execution structure with SS2026 editorial validation as the active outcome path and retail validation deferred. |
