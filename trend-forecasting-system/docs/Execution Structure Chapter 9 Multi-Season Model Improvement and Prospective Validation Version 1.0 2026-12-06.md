# Execution Structure Chapter 9 — Multi-Season Model Improvement and Prospective Validation
## Version 1.0 — 2026-12-06

**Status:** Proposed; Part 1 → Stage 0 completed  
**Purpose:** Define the evidence, data, and validation work needed before making a future supervised-model training or deployment decision.  
**Relationship to Chapter 8:** Chapter 8 remains complete with `validated_for_descriptive_review`. Chapter 9 is a proposed improvement workstream, not a correction to the Chapter 8 result.  
**Execution rule:** Each Part starts at Stage 0.  
**Database rule:** Stages are read-only unless a later stage is explicitly approved for ingestion or model-output writes.

## 1. Why Chapter 9 was proposed

Chapter 8 validated the SS2026 forecast only for descriptive post-forecast review. It did not establish production-ready binary classification performance because:

- the Random Forest predicted every eligible color as negative at the `0.50` threshold;
- positive recall and F1 were zero;
- ROC-AUC was approximately random;
- only 63 of 98 editorial canonical-NBS groups were metric-eligible;
- Google Trends coverage was sparse;
- adoption-curve values were frequently unknown;
- only one season was evaluated; and
- no true time-based holdout was available.

Chapter 9 therefore provides a structured path to determine whether the system can support a stronger future training and validation exercise. It does not assume that retraining will be approved.

## 2. Scope boundaries

Chapter 9 may review and prepare the following:

- multi-season runway, social, and Google Trends coverage;
- multi-season editorial and retail outcome coverage;
- canonical NBS identity and linkage quality;
- class balance and label completeness;
- feature-window and outcome-window separation;
- candidate training and time-based holdout seasons; and
- model, threshold, and calibration evaluation plans.

Chapter 9 must not automatically:

- add editorial or retail outcomes to pre-forecast `engineered_features`;
- retrain using SS2026 outcomes;
- alter the frozen SS2026 prediction run;
- change the production threshold based on one-season results; or
- fabricate labels for missing observations.

## 3. Source-role boundaries

| Source | Role in Chapter 9 | Timing rule |
|---|---|---|
| Vogue runway | Pre-forecast feature signal | Before the forecast cutoff |
| Instagram/social posts | Pre-forecast feature signal | Inside the approved feature window |
| Google Trends | Pre-forecast amplification signal | Inside the approved feature window |
| Editorial ground truth | Post-forecast outcome | Outside the feature window |
| Retail adoption | Separate outcome/validation evidence | Outside the feature window unless a later target design approves otherwise |

## 4. Execution map

| Part | Name | Objective | Stages |
|---|---|---|---:|
| Part 1 | Feature and outcome coverage remediation | Establish which seasons and sources are sufficiently complete | 0–3 |
| Part 2 | Multi-season training-set construction | Build and govern a candidate training dataset without leakage | 0–3 |
| Part 3 | Model retraining and threshold review | Evaluate candidate models and thresholds using approved training procedures | 0–3 |
| Part 4 | Time-based holdout evaluation | Test generalization on a later season held out from model fitting | 0–3 |

Each Part has four stages, and numbering restarts at Stage 0 for every Part.

---

# Part 1 — Feature and outcome coverage remediation

## Stage 0 — Confirm scope and readiness

**Purpose:** Confirm that the Chapter 9 objective is improvement planning, not an automatic retraining request.

**Actions:**

- identify candidate seasons;
- define the required X-side and Y-side evidence;
- preserve Chapter 8’s frozen run and descriptive status;
- confirm that no database or model write is authorized.

**Output:** Scope and readiness record.

**Status:** Complete. See `files/ch9_part1_stage0_multiseason_model_improvement_scope_20261206.md`.

## Stage 1 — Inventory multi-season sources and outcomes

**Purpose:** Count and profile runway, social, Google Trends, editorial, and retail records by season.

**Actions:**

- inventory rows, dates, seasons, years, and processing runs;
- identify missing source windows;
- distinguish missing observations from true zero values;
- record available editorial and retail outcome coverage.

**Output:** Multi-season source and outcome inventory.

**Gate:** Do not assemble a training set until coverage is documented.

## Stage 2 — Validate NBS identity and cross-source linkage

**Purpose:** Confirm that all candidate seasons use canonical NBS identity consistently.

**Actions:**

- validate NBS number and L1/L2/L3 fields;
- preserve source color terms;
- reject unsafe numeric-ID-only matches;
- identify unmatched, ambiguous, and conflicting labels.

**Output:** Cross-source NBS linkage audit.

**Gate:** Ambiguous or conflicting identity must remain excluded or separately governed.

## Stage 3 — Decide season and source eligibility

**Purpose:** Determine which seasons can proceed to candidate training-set construction.

**Actions:**

- assess feature coverage and label coverage;
- assess both-class availability;
- assess temporal completeness;
- classify each season as eligible, conditional, or excluded.

**Output:** Season/source eligibility decision.

**Gate:** Only approved eligible seasons proceed to Part 2.

---

# Part 2 — Multi-season training-set construction

## Stage 0 — Define training grain and target policy

**Purpose:** Confirm the row grain, target definition, and separation of editorial and retail outcomes.

**Actions:**

- define the canonical color-season training grain;
- confirm whether editorial and retail remain separate targets;
- define approved positive, negative, and NULL label rules;
- document how conflicting evidence is handled.

**Output:** Training-set policy.

## Stage 1 — Assemble candidate feature rows

**Purpose:** Build candidate X rows from approved pre-forecast sources only.

**Actions:**

- combine runway, social, and Google Trends features;
- preserve season, year, feature window, and run lineage;
- retain NULL versus zero distinctions;
- exclude post-outcome fields.

**Output:** Candidate multi-season feature dataset.

## Stage 2 — Attach and audit approved outcomes

**Purpose:** Attach approved Y labels without allowing outcomes to leak into X.

**Actions:**

- link editorial and/or retail outcomes through governed canonical identity;
- retain source references and label lineage;
- exclude unresolved and conflicting labels from binary training;
- report positive, negative, and NULL counts by season.

**Output:** Candidate labeled training dataset and label audit.

## Stage 3 — Validate leakage, class balance, and training readiness

**Purpose:** Confirm whether the candidate dataset is suitable for model fitting.

**Actions:**

- verify feature dates precede outcome dates;
- check duplicate rows and unique keys;
- assess class balance by season and overall;
- confirm that missingness is not being misread as negative evidence.

**Output:** Training-readiness report.

**Gate:** No model training proceeds without an approved readiness decision.

---

# Part 3 — Model retraining and threshold review

## Stage 0 — Approve model-comparison design

**Purpose:** Define candidate models, preprocessing, metrics, and reproducibility settings.

**Actions:**

- identify candidate models such as logistic regression, decision tree, and random forest;
- define required metrics: F1, ROC-AUC, PR-AUC, confusion matrix, and calibration;
- define random seeds and artifact lineage;
- preserve a validation partition separate from training data.

**Output:** Model-comparison design.

## Stage 1 — Train candidate models

**Purpose:** Fit candidate models using only the approved training partition.

**Actions:**

- train the approved candidate models;
- record parameters, features, rows, class balance, and artifacts;
- generate training and validation predictions;
- do not use the final holdout season.

**Output:** Versioned model artifacts and training report.

## Stage 2 — Review threshold and calibration behavior

**Purpose:** Assess whether the default threshold is appropriate without tuning on the final holdout.

**Actions:**

- compare threshold-dependent precision, recall, F1, and confusion matrices;
- inspect ROC and precision-recall curves;
- evaluate calibration and probability distribution;
- document any candidate threshold for later holdout testing.

**Output:** Threshold and calibration review.

## Stage 3 — Select a candidate model for holdout testing

**Purpose:** Choose a governed candidate without using the final holdout outcome labels.

**Actions:**

- compare candidate models on the approved validation partition;
- select model and threshold rules;
- freeze the candidate artifact;
- record the holdout evaluation plan.

**Output:** Frozen candidate model package.

**Gate:** Proceed to Part 4 only after the candidate is frozen.

---

# Part 4 — Time-based holdout evaluation

## Stage 0 — Freeze the temporal holdout design

**Purpose:** Select a later season as an untouched out-of-time evaluation set.

**Actions:**

- select the holdout season;
- freeze the feature cutoff and outcome window;
- confirm that holdout outcomes were not used for training or threshold selection;
- record all run and artifact IDs.

**Output:** Holdout design record.

## Stage 1 — Execute frozen holdout scoring

**Purpose:** Score the holdout features with the frozen candidate model.

**Actions:**

- generate predictions without fitting;
- preserve prediction probabilities and labels;
- record unmatched and excluded holdout rows;
- perform no model changes.

**Output:** Frozen holdout predictions.

## Stage 2 — Calculate holdout metrics and error analysis

**Purpose:** Evaluate generalization on the later season.

**Actions:**

- calculate confusion matrix, accuracy, misclassification rate, precision, recall, F1, ROC-AUC, PR-AUC, and calibration;
- calculate Top-K precision if ranking is retained;
- analyze errors by NBS color and signal coverage;
- compare against majority and proxy baselines.

**Output:** Time-based holdout evaluation report.

## Stage 3 — Final readiness decision

**Purpose:** Decide whether the evidence supports further research, controlled pilot use, or deployment review.

**Actions:**

- review holdout metrics and limitations;
- confirm reproducibility and leakage controls;
- approve one final status;
- define the next Chapter, if any.

**Possible statuses:**

- `validated_for_research_use`;
- `validated_for_controlled_pilot`;
- `blocked_insufficient_generalization`; or
- `blocked_data_coverage_or_linkage`.

**Output:** Final Chapter 9 validation sign-off.

---

## 5. Current execution status

| Location | Status |
|---|---|
| Chapter 9 → Part 1 → Stage 0 | Complete |
| Chapter 9 → Part 1 → Stage 1 | Not started |
| Chapter 9 → Part 1 → Stages 2–3 | Not started |
| Chapter 9 → Parts 2–4 | Not started |

The next executable step is:

```text
Chapter 9 → Part 1 → Stage 1 — Multi-season source and outcome inventory
```

No stage after Part 1 → Stage 0 is approved or executed by this document alone.
