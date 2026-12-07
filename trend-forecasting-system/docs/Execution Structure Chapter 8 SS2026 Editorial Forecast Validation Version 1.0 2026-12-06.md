# Execution Structure Chapter 8 — SS2026 Editorial Forecast Validation
## Version 1.0 — 2026-12-06

**Status:** Planned; staging has not started  
**Purpose:** Validate the frozen SS2026 Random Forest forecast against the actual SS2026 editorial outcomes.  
**Execution rule:** Each Part starts at Stage 0.  
**Database rule:** The validation stages are read-only unless a later stage is explicitly approved for a write.

## 1. Scope

This chapter evaluates whether the frozen SS2026 forecast agreed with the observed editorial outcomes. It does not retrain the model, change `engineered_features`, overwrite `model_predictions`, or add editorial outcomes to the forecast inputs.

The validation relationship is:

```text
engineered_features → model_predictions → editorial_ground_truth
       X                  forecast                  actual Y
```

The active prediction target is:

```text
editorial_ground_truth.editorial_label
```

The active forecast output is stored in:

```text
model_predictions.probability_high_impact
model_predictions.predicted_label
```

## 2. Source tables and keys

| Role | Table | Key fields |
|---|---|---|
| Forecast inputs | `engineered_features` | `feature_id`, `color_id`, `season`, `year`, `run_id` |
| Forecast output | `model_predictions` | `prediction_id`, `feature_id`, `color_id`, `run_id`, `probability_high_impact`, `predicted_label` |
| Actual editorial outcome | `editorial_ground_truth` | `feature_id`, `editorial_label`, `label_source`, `label_method`, `annotated_at` |
| Color description | `colors` | `color_id`, `color_name` |

Preferred linkage:

```text
model_predictions.feature_id = editorial_ground_truth.feature_id
```

Fallback linkage may use `color_id + season + year` only after duplicate and grain checks pass. A fallback match must be recorded as lower-confidence lineage.

## 3. Outcome policy

| Editorial value | Validation meaning |
|---:|---|
| `1` | Editorial adoption was confirmed in the approved SS2026 article universe |
| `0` | The color was absent after the complete approved article review |
| `NULL` | Evidence was unresolved, ambiguous, or incomplete; exclude from binary metrics |

Editorial ground truth is a post-forecast outcome. It may be used to evaluate the prediction, but it must not be added to the SS2026 pre-forecast feature vector for this validation.

# Part 1 — Forecast and outcome freeze

## Stage 0 — Confirm the validation objective

**Action items**

- Confirm that the objective is post-forecast editorial validation.
- Confirm the active model artifact and SS2026 prediction run.
- Confirm that no retraining occurs in this chapter.
- Confirm that retail outcomes are outside this chapter.

**Output**

- Scope confirmation record.
- Approved prediction run ID.
- Approved editorial outcome target.

**Gate**

Proceed only when the prediction run and target are explicitly identified.

## Stage 1 — Freeze prediction lineage

**Action items**

- Record the selected `model_predictions.run_id`.
- Record the model version, artifact path, creation timestamp, and feature run ID.
- Count prediction rows and distinct colors.
- Confirm that the prediction run is not modified during validation.

**Output**

- Prediction lineage report.
- Frozen prediction-row count.

**Gate**

The selected prediction run must be reproducible and internally consistent.

## Stage 2 — Freeze the editorial outcome window

**Action items**

- Record the approved SS2026 editorial article universe.
- Record the outcome-window start and end dates.
- Confirm article URLs, publication dates, and source names.
- Exclude articles outside the approved outcome window unless explicitly approved.

**Output**

- Editorial outcome-window report.
- Frozen article-source list.

**Gate**

The editorial evidence set must be complete enough for the approved review policy.

# Part 2 — Prediction-to-editorial linkage

## Stage 0 — Audit editorial-label readiness

**Action items**

- Count SS2026 rows in `editorial_ground_truth`.
- Count values of `editorial_label` by `1`, `0`, and `NULL`.
- Check that NBS mappings and `color_id` values are valid.
- Check for duplicate editorial labels at the intended grain.

**Output**

- Editorial-label readiness report.

**Gate**

Only approved binary labels enter metric calculations.

## Stage 1 — Link using `feature_id`

**Action items**

- Join the frozen prediction run to `editorial_ground_truth` using `feature_id`.
- Count exact matches, unmatched predictions, duplicate matches, and NULL labels.
- Preserve unmatched and NULL rows for audit.

**Output**

- Exact-linkage dataset.
- Linkage exception report.

**Gate**

No metric is calculated until duplicate and unmatched records are explained.

## Stage 2 — Resolve approved fallback matches

**Action items**

- Use `color_id + season + year` only for records without an exact `feature_id` match.
- Confirm that the fallback key maps to one prediction and one editorial outcome.
- Mark fallback rows with a lineage status such as `fallback_color_season_year`.
- Do not force ambiguous or duplicate matches.

**Output**

- Combined validation dataset with `link_method` and `link_status`.

**Gate**

Fallback matches must be unique and auditable.

## Stage 3 — Create the metric-eligible set

**Action items**

- Keep only rows with approved `editorial_label` values `0` or `1`.
- Exclude `NULL`, unresolved, duplicate, or invalid-link rows.
- Record the number of eligible rows, positives, negatives, and excluded rows.
- Confirm that the eligible set contains both classes before calculating ROC-AUC or PR-AUC.

**Output**

- Frozen SS2026 editorial validation dataset.
- Coverage summary.

**Gate**

The dataset must contain both classes for binary performance metrics. If not, report descriptive results only.

# Part 3 — Performance and error analysis

## Stage 0 — Generate confusion matrices

**Action items**

- Compare `predicted_label` with `editorial_label`.
- Generate the confusion matrix for the approved eligible set.
- Report true negatives, false positives, false negatives, and true positives.
- Report accuracy and misclassification rate.

**Output**

- SS2026 editorial confusion matrix.
- Misclassification summary.

## Stage 1 — Calculate threshold and ranking metrics

**Action items**

- Calculate precision, recall, and F1.
- Calculate ROC-AUC only when both actual classes are present.
- Calculate PR-AUC when both classes and valid probabilities are present.
- Calculate Brier score or another calibration measure where appropriate.
- Report Top-7 and Top-10 precision if the ranking use case is retained.

**Output**

- SS2026 editorial performance report.

**Interpretation rule**

Metrics must be labeled as post-forecast SS2026 validation metrics. They must not be described as training performance.

## Stage 2 — Analyze errors by color and signal coverage

**Action items**

- List false positives and false negatives by NBS color.
- Compare runway, social, and Google Trends coverage for error cases.
- Identify whether errors are associated with sparse Trends data, missing social signals, or ambiguous labels.
- Check whether editorial fields were accidentally included as post-outcome inputs.

**Output**

- Color-level error analysis.
- Data-coverage explanation for major errors.

## Stage 3 — Compare against the proxy baseline

**Action items**

- Evaluate the frozen Random Forest predictions against the preserved proxy baseline.
- Use the same eligible editorial outcome set for both comparisons.
- Report differences in ranking, top-K hits, false positives, and false negatives.
- Do not replace the proxy artifact.

**Output**

- Editorial model versus proxy comparison report.

# Part 4 — Validation sign-off and next action

## Stage 0 — Review limitations

**Action items**

- Record eligible-row coverage and excluded-row counts.
- Record whether both classes were available.
- Record whether the result is descriptive, evaluative, or suitable for future training.
- Record any remaining leakage or linkage concerns.

**Output**

- Validation limitation statement.

## Stage 1 — Approve validation status

**Possible statuses**

- `validated_for_descriptive_review`
- `validated_for_holdout_metrics`
- `blocked_insufficient_label_coverage`
- `blocked_linkage_quality`

**Action items**

- Approve one status.
- Preserve the prediction run and validation report.
- Do not retrain the model unless a later chapter explicitly authorizes it.

**Output**

- SS2026 editorial validation sign-off.

## Stage 2 — Define the next chapter

Possible next actions are:

- multi-season supervised retraining;
- threshold review;
- retail-outcome validation;
- feature-leakage remediation; or
- deployment-readiness review.

No next action is considered complete until it receives its own Chapter, Part, and Stage designation.

## 4. Core validation query pattern

```sql
WITH frozen_predictions AS (
    SELECT
        mp.prediction_id,
        mp.feature_id,
        mp.color_id,
        mp.run_id,
        mp.probability_high_impact,
        mp.predicted_label
    FROM model_predictions mp
    WHERE mp.run_id = :prediction_run_id
), linked_outcomes AS (
    SELECT
        fp.*,
        gt.editorial_label,
        gt.label_source,
        gt.label_method
    FROM frozen_predictions fp
    JOIN editorial_ground_truth gt
      ON gt.feature_id = fp.feature_id
)
SELECT *
FROM linked_outcomes
WHERE editorial_label IN (0, 1);
```

This query is a validation pattern only. It does not update any table.

## 5. Required final documentation

The final Chapter 8 package should include:

- prediction lineage and run ID;
- editorial outcome-window definition;
- exact and fallback linkage counts;
- eligible and excluded row counts;
- class balance;
- confusion matrix;
- accuracy and misclassification rate;
- F1, ROC-AUC, PR-AUC, and calibration metrics where valid;
- color-level error analysis;
- comparison with the proxy baseline;
- leakage and limitation statement; and
- final validation status.

**Document status:** Planning complete; execution begins at **Chapter 8 → Part 1 → Stage 0**.
