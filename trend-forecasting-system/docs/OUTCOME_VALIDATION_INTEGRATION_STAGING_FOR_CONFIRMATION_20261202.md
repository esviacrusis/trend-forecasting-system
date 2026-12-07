# Outcome Validation Integration

## Staging Process for Confirmation

**Document date:** 2026-12-02  
**Status:** Proposed staging plan; execution requires confirmation  
**Scope:** Combine editorial ground truth and retail adoption outcomes with the SS2025 engineered-feature run for validation

## 1. Purpose

This document defines the staging approach for moving from separately prepared editorial and retail outcomes to a controlled outcome-validation dataset.

The process does not merge editorial or retail data into `engineered_features`. Instead, it creates a separate validation layer:

```text
engineered_features = X
editorial_ground_truth = editorial Y component
retail outcome dataset = retail Y component
        ↓
outcome_validation_dataset
```

The current proxy model remains available as a baseline until the outcome-label policy is approved.

## 2. Current inputs

### Engineered features

```text
run_id: bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
rows: 80
season/year: Spring 2025
feature window: 2024-08-01 through 2024-11-30
```

### Editorial outcome

Prepared editorial load file:

```text
files/stage5output_editorial_ground_truth_load_20261201.csv
```

Current prepared coverage:

- 5 linked feature IDs;
- 5 confirmed positive labels;
- 16 valid but unlinked NBS candidates retained for audit;
- 12 source rows retained for scope/date review;
- no negative labels.

The final database ingestion into `editorial_ground_truth` has not yet been executed.

### Retail outcome

Prepared retail outcome dataset:

```text
files/stage5output_retail_outcome_training_dataset_20261202.csv
```

Current prepared coverage:

- 40 linked feature IDs;
- 40 provisional positive presence labels;
- 96 unlinked retail outcomes retained for audit;
- no negative labels;
- product counts and adoption scores not populated.

## 3. Frozen temporal policy

```text
Feature/input window: 2024-08-01 through 2024-11-30
Editorial outcome window: 2025-01-01 through 2025-07-31
Retail outcome window: 2025-01-01 through 2025-07-31
```

Editorial and retail observations are post-forecast outcomes. They must not be copied into the pre-forecast feature vector.

## 4. Proposed staging stages

### Stage 0 — Scope and execution confirmation

Confirm:

- target engineered-feature run;
- editorial and retail outcome windows;
- positive-only initial label policy;
- missing labels remain `NULL`;
- no editorial or retail columns are added to `engineered_features`;
- current proxy model remains the baseline.

Expected output:

```text
stage0output_outcome_validation_integration_scope_20261202.md
```

**Confirmation gate:** execution stops unless the scope and label policy are approved.

### Stage 1 — Controlled editorial ingestion

Actions:

- create an editorial ingestion run;
- load the 5-row editorial Stage 5 file;
- validate foreign-key linkage to `engineered_features`;
- validate that all inserted labels equal `1`;
- verify no duplicate `feature_id` values;
- close the run only after validation passes.

Expected output:

```text
stage1output_editorial_ground_truth_ingestion_20261202.md
```

**Confirmation gate:** confirm the 5 confirmed-positive editorial rows before database insertion.

### Stage 2 — Freeze retail outcome input

Actions:

- use the 40-row linked retail Stage 5 dataset;
- preserve the 96 unlinked outcomes separately;
- confirm the provisional presence-based label definition;
- confirm that missing product counts do not create a score;
- preserve retail source and outcome-window lineage.

Expected output:

```text
stage2output_retail_outcome_input_freeze_20261202.md
```

**Confirmation gate:** confirm that retail labels represent validated presence, not sales or demand.

### Stage 3 — Build outcome-validation dataset

Actions:

Create a left join from all 80 feature rows to the editorial and retail outcomes using:

```text
feature_id
```

The output must include:

```text
feature_id
color_id
season
year
feature_run_id
editorial_label
retail_adoption_label
editorial_evidence_count
retail_observation_count
retail_retailer_count
editorial_outcome_window
retail_outcome_window
outcome_coverage_status
```

Rows without a confirmed outcome remain `NULL`. They are not assigned zero.

Expected output:

```text
stage3output_outcome_validation_dataset_20261202.csv
stage3output_outcome_validation_dataset_20261202.md
```

**Confirmation gate:** confirm that the dataset is a validation layer and does not modify `engineered_features`.

### Stage 4 — Coverage and agreement analysis

Calculate:

- total feature rows;
- editorial-labeled rows;
- retail-labeled rows;
- rows with both labels;
- rows with neither label;
- editorial/retail agreement;
- editorial-positive and retail-positive overlap;
- unlinked and insufficient evidence;
- label balance and coverage rate.

Expected output:

```text
stage4output_outcome_coverage_agreement_20261202.md
```

**Confirmation gate:** review coverage before defining a combined target.

### Stage 5 — Evaluate the proxy model against separate outcomes

Use the existing proxy model predictions and compare them separately against:

```text
editorial_label
retail_adoption_label
```

Do not combine labels at this stage.

Report:

- precision and recall where sample size permits;
- positive-prediction overlap;
- false positives and false negatives;
- editorial versus retail agreement;
- coverage limitations;
- results by NBS color and feature coverage.

Expected output:

```text
stage5output_proxy_outcome_validation_20261202.md
```

**Confirmation gate:** approve whether the proxy is useful as a baseline against the available outcomes.

### Stage 6 — Decide the final outcome-label policy

Only after Stage 4 and Stage 5 review, consider one of the following:

```text
editorial only
retail only
editorial AND retail
editorial OR retail
weighted composite outcome score
```

The selected policy must be versioned and documented before creating:

```text
validated_high_impact_label
```

Expected output:

```text
stage6output_outcome_label_policy_decision_20261202.md
```

**Confirmation gate:** explicit approval is required before creating a combined label or outcome-based training target.

## 5. Data-boundary rules

The integration process must preserve these boundaries:

| Data | Role | Destination |
|---|---|---|
| Runway, social, Google Trends | Pre-forecast X | `engineered_features` |
| Editorial evidence | Post-forecast Y component | `editorial_ground_truth` / validation layer |
| Retail adoption evidence | Post-forecast Y component | Retail outcome dataset / validation layer |
| Combined label | Future governed Y | Training/evaluation dataset only |

## 6. Current limitations

- Editorial coverage is currently limited to 5 linked positives.
- Retail coverage is currently limited to 40 linked positives.
- There are no confirmed negative labels.
- Retail product counts are missing.
- Retail adoption scores are not computed.
- Only one forecast season is currently available.
- A combined editorial/retail label has not been approved.

These limitations affect outcome evaluation and final supervised training, but they do not invalidate the current proxy baseline.

## 7. Execution boundary

This document is a confirmation plan. It does not execute editorial ingestion, create the outcome-validation dataset, evaluate the proxy, or modify any database table.

Execution begins only after explicit confirmation of Stage 0.

## 8. Traceability

- Editorial staging specification: `docs/EDITORIAL_GROUND_TRUTH_FINAL_STAGING_AND_INGESTION_20261201.md`
- Retail Part 2 specification: `docs/RETAIL_VALIDATION_DATASET_PART2_FINAL_STAGING_AND_OUTCOME_LINKAGE_20261201.md`
- Outcome-label specification: `docs/OUTCOME_LABELS_PROXY_EDITORIAL_RETAIL_SPEC_20261201.md`
- Editorial load file: `files/stage5output_editorial_ground_truth_load_20261201.csv`
- Retail outcome file: `files/stage5output_retail_outcome_training_dataset_20261202.csv`
- Feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-02 02:30 PST

This document formalizes the confirmation-based integration plan for editorial and retail outcomes. It preserves separate labels, separates outcome data from `engineered_features`, and defers any combined target until coverage and agreement are evaluated. No data was changed.
