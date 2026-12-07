# Chapter 6 → Part 2 → Stage 3 — SS2026 editorial evaluation linkage

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **BLOCKED — label aggregation conflicts**  
Execution type: read-only evaluation-dataset construction

Input labels: `/Users/eric/Documents/CSUEB Subjects/2026 Spring/BAN 693 Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch6_part2_stage2_ss2026_editorial_labels_20261205.csv`  
Output dataset: `/Users/eric/Documents/CSUEB Subjects/2026 Spring/BAN 693 Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch6_part2_stage3_ss2026_editorial_evaluation_dataset_20261205.csv`  
Conflict audit: `/Users/eric/Documents/CSUEB Subjects/2026 Spring/BAN 693 Capstone/Codes/trend-forecasting-system-final/trend-forecasting-system/files/ch6_part2_stage3_ss2026_editorial_label_conflicts_20261205.csv`

## Frozen lineage

- Feature run ID: `83204b96-7128-4dc4-9c58-89a923f6488e`
- Prediction run ID: `674dbba9-0931-49ec-8617-7460703f76e7`
- Scope: `Spring 2026`
- Model version: `model4_rf_editorial_v1`
- NBS reference: `NBS-SP-440`

## Linkage result

- Approved labeled source rows received: **142**
- Unique non-conflicting NBS colors available for linkage: **57**
- Linked to `feature_id` and `prediction_id`: **48**
- Unlinked approved labels: **9**
- Linked positives: **19**
- Linked negatives: **29**
- NBS colors with conflicting source labels: **16**
- Non-conflicting NBS colors with multiple source terms: **8**
- Candidate labels excluded because they were NULL: **41**

## Join rule

The join uses the authoritative NBS-aligned `canonical_color_id` from Stage 1/2 against the SS2026 `engineered_features.color_id` and `model_predictions.color_id`. Source workbook color IDs are retained for audit but are not used as the database linkage key.

## Decision

The evaluation dataset contains only non-conflicting NBS rollups, but Stage 4 is blocked until the conflicting NBS colors receive an explicit aggregation decision. It is not a database ingestion file, and it does not modify `editorial_ground_truth`, `engineered_features`, or `model_predictions`.

## Next action

Resolve the NBS label conflicts, then rerun Chapter 6 → Part 2 → Stage 3 before Stage 4.
