# Editorial Ground Truth — Final Staging and Ingestion Specification

**Document date:** 2026-12-01  
**Status:** Final execution guide; staging not yet executed  
**Scope:** Spring/Summer 2025 editorial validation outcome

## 1. Purpose

This document is the final technical guide for moving the approved editorial article evidence into the `editorial_ground_truth` table.

The process is intentionally separated into:

1. article-level evidence staging;
2. NBS color validation;
3. aggregation and feature linkage; and
4. final positive-label ingestion.

The process will ingest confirmed editorial positives first. Insufficient, unmatched, or unsupported negative evidence will remain in audit outputs until a negative-label coverage policy is approved.

## 2. Scope and temporal policy

| Item | Approved value |
|---|---|
| Forecast season | Spring 2025 |
| Runway/input context | SS2025 runway season/year |
| Editorial outcome window | 2025-01-01 through 2025-07-31 |
| Forecast feature window | 2024-08-01 through 2024-11-30 |
| Canonical color reference | NBS-aligned `color_canonical` |
| Accepted editorial mappings | 36 supplied color terms, subject to staging validation |
| Initial label policy | Confirmed positives only |
| Negative-label policy | Deferred |
| Target engineered-feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |

Editorial evidence is post-forecast validation data. It must not be inserted into the pre-forecast `engineered_features` input vector.

## 3. Current database structure

The live `editorial_ground_truth` table currently contains:

```text
feature_id       uuid, primary key, foreign key to engineered_features
editorial_label  integer, constrained to 0 or 1
label_source     text
label_method     text
notes            text
annotated_at     timestamptz
```

Current live state:

- `editorial_ground_truth`: 0 rows;
- `engineered_features`: populated;
- `color_canonical`: 267 rows;
- final label table requires an existing `feature_id`;
- one final editorial row is allowed per `feature_id`.

### Structural implication

The final table is an aggregated label table, not an article-observation table. Article-level evidence must remain in staging or an audit file before being reduced to one final label per feature.

The final table does not currently contain direct `color_id`, season/year, outcome-window, article URL, or ingestion-run columns. These values must be preserved in staging and summarized in `notes` and `label_source` for the initial ingestion. A future schema enhancement may add dedicated lineage columns.

## 4. Source evidence policy

The approved source evidence contains editorial article color terms with accepted NBS equivalents. The source mapping is authoritative for this initial run and supersedes evaluator-based review for the 36 accepted mappings.

Each staged evidence row must preserve:

```text
article reference
publication/source
article date
raw color term
canonical NBS color ID
canonical NBS name
mapping status
mapping confidence or supplied validation status
season
year
outcome window
source file
```

The process must not infer a negative outcome merely because no matching article is present.

## 5. Final data flow

```text
Editorial reference file
        ↓
Stage 1: source profile and NBS validation
        ↓
Stage 2: article evidence normalization
        ↓
Stage 3: confirmed-positive aggregation
        ↓
Stage 4: engineered-feature linkage
        ↓
Stage 5: final load preparation
        ↓
Stage 6: controlled ingestion and validation
        ↓
editorial_ground_truth
```

## 6. Staging stages

### Stage 0 — Scope, policy, and run freeze

Actions:

- confirm the source file and accepted 36 mappings;
- confirm Spring 2025 scope;
- confirm editorial outcome window: 2025-01-01 through 2025-07-31;
- confirm target engineered-feature run;
- freeze the confirmed-positive-only policy;
- explicitly defer negative labels.

Exit criteria:

- source and feature run are identified;
- no database writes occur;
- policy is recorded in the stage output.

Expected output:

```text
stage0output_editorial_ground_truth_scope_policy_20261201.md
```

### Stage 1 — Source profile and NBS validation

Actions:

- profile the editorial reference file;
- count rows, articles, raw terms, and distinct mapped colors;
- verify each accepted NBS ID exists in `color_canonical`;
- preserve source article references;
- identify duplicate article/color records;
- separate unresolved or insufficient mappings.

Exit criteria:

- all accepted mappings are NBS-valid;
- source dates are checked against the outcome window;
- unresolved items are isolated;
- no labels are assigned yet.

Expected outputs:

```text
stage1output_editorial_ground_truth_source_profile_20261201.md
stage1output_editorial_ground_truth_nbs_validation_20261201.csv
```

### Stage 2 — Article evidence normalization

Actions:

- normalize article dates and source names;
- normalize raw color terms;
- standardize canonical NBS IDs and names;
- preserve one row per article/color observation;
- attach season/year and outcome-window metadata;
- retain source-file lineage.

Exit criteria:

- article-level rows have valid NBS IDs or an explicit unresolved status;
- no source evidence is silently discarded;
- duplicate handling is documented.

Expected outputs:

```text
stage2output_editorial_ground_truth_article_observations_20261201.csv
stage2output_editorial_ground_truth_unresolved_review_20261201.csv
```

### Stage 3 — Confirmed-positive aggregation

Actions:

Aggregate article observations by:

```text
canonical color_id + season + year
```

For each aggregate:

- count supporting articles;
- preserve article references;
- preserve NBS mapping status;
- classify evidence as confirmed positive, insufficient, or unmatched.

Only confirmed-positive aggregates proceed to feature linkage.

Exit criteria:

- each positive candidate has a documented evidence basis;
- insufficient and unmatched items remain outside the final label set;
- no negative labels are generated.

Expected outputs:

```text
stage3output_editorial_ground_truth_confirmed_positive_candidates_20261201.csv
stage3output_editorial_ground_truth_insufficient_unmatched_20261201.csv
```

### Stage 4 — Link to engineered features

Actions:

Join confirmed positives to `engineered_features` using:

```text
color_id
season = Spring
year = 2025
run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

The target result is:

```text
one confirmed editorial outcome → one feature_id
```

Any positive candidate without a matching `feature_id` is written to the audit output and is not inserted.

Exit criteria:

- every load candidate has one valid `feature_id`;
- all feature IDs belong to the target run;
- no duplicate feature IDs exist in the load candidate;
- unmatched candidates are preserved separately.

Expected outputs:

```text
stage4output_editorial_ground_truth_feature_linkage_20261201.csv
stage4output_editorial_ground_truth_unlinked_candidates_20261201.csv
```

### Stage 5 — Final load preparation

Actions:

Prepare the final table shape:

```text
feature_id
editorial_label = 1
label_source
label_method
notes
annotated_at
```

The `notes` field must preserve, at minimum:

- source file;
- article count;
- accepted NBS mapping reference;
- outcome window;
- target engineered-feature run ID.

The `label_method` should identify this policy, for example:

```text
confirmed_editorial_positive_nbs_validated_ss2025
```

Exit criteria:

- all labels equal `1`;
- all `feature_id` values are non-null;
- all feature IDs exist in `engineered_features`;
- no duplicate feature IDs exist;
- no negative labels are included.

Expected outputs:

```text
stage5output_editorial_ground_truth_load_20261201.csv
stage5output_editorial_ground_truth_load_validation_20261201.md
```

### Stage 6 — Controlled ingestion and database validation

Actions:

- create an editorial ingestion run in `runs`;
- load only the Stage 5 final file;
- use an idempotent insert/upsert strategy keyed by `feature_id`;
- validate the foreign key;
- validate label values;
- validate duplicate counts;
- close the run only after all checks pass.

Required database checks:

```sql
editorial_label IN (0, 1)
feature_id IS NOT NULL
feature_id exists in engineered_features
duplicate feature_id count = 0
inserted editorial_label = 1 for all initial rows
```

Expected outputs:

```text
stage6output_editorial_ground_truth_ingestion_20261201.md
```

## 7. Initial label policy

The first ingestion will contain confirmed positives only:

```text
confirmed editorial evidence → editorial_label = 1
insufficient evidence → staging review only
unmatched evidence → staging review only
no confirmed evidence → not automatically 0
```

Negative-label creation is deferred until the project approves a coverage rule demonstrating that the editorial source window is sufficiently complete to support a non-adoption conclusion.

## 8. Acceptance criteria

The Part 1 ingestion is accepted only when:

- NBS IDs are valid against the 267-row `color_canonical` table;
- article dates are within 2025-01-01 through 2025-07-31 or explicitly documented;
- target features belong to run `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`;
- every inserted row has one valid `feature_id`;
- every inserted label equals `1`;
- no duplicate `feature_id` exists;
- unmatched and insufficient records are preserved;
- the ingestion run is recorded in `runs`;
- no editorial outcome data is added to `engineered_features`.

## 9. Relationship to machine learning

For SS2025:

```text
Vogue/runway + social + Google Trends
        → engineered_features = X

Editorial ground truth
        → editorial_label = Y component

Retail adoption
        → retail_adoption_label = Y component
```

The editorial label will initially be used for outcome validation. It will not replace the proxy label until outcome-based training is separately implemented and approved.

## 10. Execution boundary

This document finalizes the plan only. No Stage 0–6 staging or database ingestion action is authorized by the document itself.

Execution begins only when the user explicitly requests Stage 0.

## 11. Traceability

- Architecture: `docs/EDITORIAL_RETAIL_ML_ARCHITECTURE_EXISTING_VS_TOBE_20261130.md`
- Outcome-label specification: `docs/OUTCOME_LABELS_PROXY_EDITORIAL_RETAIL_SPEC_20261201.md`
- Editorial staging history: `docs/EDITORIAL_GROUND_TRUTH_STAGING_PROCESS_20261130.md`
- Target engineered-feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Canonical reference: `public.color_canonical`
- Final destination: `public.editorial_ground_truth`

### Revision notation — 2026-12-01 22:30 PST

This document supersedes the prior editorial staging sequence for execution planning. It formalizes confirmed-positive-only ingestion, separates article evidence from final labels, links labels to the selected engineered-feature run, and defers negative-label creation. No data was changed by this documentation update.
