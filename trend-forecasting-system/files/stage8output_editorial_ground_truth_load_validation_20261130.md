# Stage 8 Editorial Ground Truth Load Validation

    stage: 8
    status: blocked
    database_written: no

## Validation checks

- PASS — candidate_rows_present
- PASS — positive_label_rows
- PASS — held_rows_excluded
- PASS — labels_valid_0_or_1
- FAIL — feature_ids_present
- PASS — feature_link_keys_unique
- PASS — nbs_ids_valid
- PASS — positive_evidence_present
- PASS — source_lineage_present

## Results

- Candidate rows: 29
- Positive load candidates: 21
- Held rows excluded: 8
- Feature IDs populated: 0
- Database ingestion: not performed

## Blocking condition

The final projection cannot be ingested until each positive candidate is linked to an existing `engineered_features.feature_id`.
