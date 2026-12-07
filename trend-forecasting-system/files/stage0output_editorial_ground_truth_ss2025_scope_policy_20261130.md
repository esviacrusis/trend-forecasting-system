# Stage 0 Output — SS2025 Editorial Ground Truth Scope and Label Policy

## Execution status

    stage: 0
    status: complete
    executed_at: 2026-11-30
    database_written: no

## 1. Approved source

Primary reference:

    /Users/eric/Downloads/editorial_ground_truth_ingest.csv

Historical provenance only:

    /Users/eric/Downloads/Editorial_Ground_Truth_Dataset_2.xlsx

The Excel workbook is not combined with the current CSV because the two sources use different data grains and evidence representations.

## 2. Approved scope

Selection rule:

    season_label = SS2025

Equivalent validation values:

    season = SS
    year = 2025

Observed scope result:

    total source rows: 915
    selected SS2025 rows: 183
    positive candidate labels: 25
    zero candidate labels: 158
    aggregated article mentions: 35
    populated article URL values: 25
    unique article URLs: 5

## 3. Color-standard policy

Authoritative standard:

    267-color ISCC-NBS reference

Reference version used for validation:

    NBS-SP-440

Rules:

- Use `iscc_level3` as the controlled mapping input.
- Preserve the source CSV `color_id` as `source_color_id` for lineage.
- Use `iscc_nbs_number` as the authoritative NBS color key.
- Do not infer NBS identity from the source numeric `color_id`.
- Preserve the exact NBS reference artifact with the staging run for reproducibility.

Validation result:

    112 distinct SS2025 level-3 names checked
    112 resolved to the NBS reference
    0 unresolved names

## 4. Label policy

The CSV's `editorial_label` is a candidate label, not yet a final supervised-learning target.

Positive candidate:

    editorial_label = 1

The positive candidate must retain supporting evidence and pass the evidence/date/coverage review in Stage 3.

Zero candidate:

    editorial_label = 0

The 158 zero-label rows have blank evidence fields. They are therefore treated as candidate negatives only, not verified negatives. They must not be loaded as final negative training labels until adequate editorial coverage is confirmed.

Unknown or held-out status:

Rows with insufficient evidence or unresolved temporal coverage remain in staging review and are excluded from final binary-label ingestion until resolved.

## 5. Temporal policy

The source file does not contain an explicit forecast cutoff or outcome-window start/end fields.

Therefore:

- no cutoff date is inferred in Stage 0;
- no outcome-window dates are invented;
- temporal eligibility must be confirmed before final label assignment and ingestion;
- article dates remain source evidence for Stage 3 review.

## 6. Stage 0 exit criteria

| Check | Result |
|---|---|
| Current CSV identified as primary reference | Pass |
| SS2025 filter defined | Pass |
| Expected selected-row count established | Pass: 183 |
| Candidate label counts established | Pass: 25 positive, 158 zero |
| NBS reference and version identified | Pass: 267 colors, NBS-SP-440 |
| NBS level-3 resolution checked | Pass: 112 of 112 |
| Zero-label policy established | Pass: candidate negatives only |
| Forecast cutoff documented | Pending confirmation |
| Outcome window documented | Pending confirmation |
| Database ingestion performed | No |

## Stage 0 decision

Proceed to Stage 1 using the new CSV filtered to SS2025. Do not ingest labels, create `feature_id` links, or treat zero-label rows as verified negatives until the later evidence, temporal, and feature-linkage stages are complete.
