# SS2024 Editorial Ground Truth Staging and Ingestion Recommendation

**Document date:** 2026-12-02  
**Status:** Recommendation and staged execution plan; no ingestion performed

## 1. Recommendation

Prepare SS2024 editorial evidence separately, map article color terms to the 267-color ISCC-NBS standard, and delay database ingestion until the corresponding SS2024 `engineered_features.feature_id` values exist.

The current `editorial_ground_truth` table is keyed by `feature_id` and does not contain season/year columns. The existing five rows are SS2025 outcomes and must not be reused for SS2024.

Recommended sequence:

```text
SS2024 articles
    ↓
NBS-validated editorial observations
    ↓
SS2024 feature linkage
    ↓
editorial_ground_truth load file
    ↓
controlled ingestion
```

## 2. SS2024 scope

| Item | Recommended value |
|---|---|
| Season | Spring / SS |
| Forecast year | 2024 |
| Runway/input period | 2023 runway season and pre-forecast inputs |
| Editorial outcome window | January 1–July 31, 2024, subject to source availability |
| Canonical standard | ISCC-NBS, all 267 canonical records |
| Initial label policy | Confirmed positives only; unresolved evidence remains `NULL`/audit-only |
| Target table | `editorial_ground_truth` |
| Required linkage | SS2024 `feature_id` |

The outcome window should be confirmed against the actual SS2024 forecast cutoff before loading. It must remain post-forecast to prevent leakage.

## 3. Current evidence and gap

- SS2024 runway source data is available.
- SS2024 social extraction has now been ingested under run ID `92f3694f-0159-462c-926f-088bd2e65a23`.
- SS2024 Google Trends source data is available for the pre-forecast window.
- The current editorial table contains only five SS2025 rows.
- No SS2024 editorial source file or confirmed SS2024 article set has yet been approved.
- SS2024 engineered-feature IDs must be created before final editorial linkage.

## 4. Staging process

### Stage 0 — Scope and source confirmation

Actions:

- confirm SS2024 season/year and forecast cutoff;
- confirm January 1–July 31, 2024 as the provisional outcome window;
- identify the authoritative SS2024 editorial reference file or article set;
- confirm that SS2025 editorial rows will not be reused; and
- record the future SS2024 feature-run ID when available.

Expected outputs:

```text
stage0output_ss2024_editorial_scope_20261202.md
stage0output_ss2024_editorial_source_manifest_20261202.csv
```

Confirmation gate: approve the article source and outcome window.

### Stage 1 — Source article and date audit

Actions:

- inventory article URL, publication, title, publication date, and source file;
- verify articles fall within the approved SS2024 outcome window;
- separate verified dates from unverified dates;
- retain duplicate articles for deduplication review; and
- exclude future or pre-outcome articles from positive-label evidence.

Expected outputs:

```text
stage1output_ss2024_editorial_source_profile_20261202.csv
stage1output_ss2024_editorial_date_scope_review_20261202.csv
```

Confirmation gate: approve eligible SS2024 articles.

### Stage 2 — Extract and normalize article color terms

Actions:

- preserve each article’s original color wording;
- normalize spelling, case, punctuation, and whitespace;
- create one observation per article/color term;
- preserve article URL and source lineage; and
- retain text-only evidence explicitly.

Expected output:

```text
stage2output_ss2024_editorial_article_observations_20261202.csv
```

Confirmation gate: approve the extracted article color terms.

### Stage 3 — Map article terms to NBS

Actions:

- compare normalized terms with the NBS canonical names and approved source mappings;
- assign `iscc_nbs_number`, `iscc_nbs_level1`, `iscc_nbs_level2`, and `iscc_nbs_level3`;
- preserve Pantone or source terms only as evidence, not as canonical IDs;
- assign `mapped`, `ambiguous`, or `unmapped`; and
- record mapping confidence and mapping/reference versions.

Because the current editorial evidence is text-only, visual Delta E mapping is not available unless article images are separately supplied. Exact or source-validated mappings should be distinguished from inferred mappings.

Expected outputs:

```text
stage3output_ss2024_editorial_nbs_mapping_20261202.csv
stage3output_ss2024_editorial_nbs_mapping_20261202.md
```

Confirmation gate: approve the NBS mappings that qualify as confirmed editorial positives.

### Stage 4 — Aggregate confirmed editorial positives

Actions:

- aggregate by NBS color, season, and year;
- count article observations and unique articles;
- retain publication and URL evidence;
- assign `editorial_label_candidate = 1` only to approved positives; and
- retain insufficient, ambiguous, and unmapped terms separately.

Expected outputs:

```text
stage4output_ss2024_editorial_confirmed_positive_candidates_20261202.csv
stage4output_ss2024_editorial_unresolved_audit_20261202.csv
```

Confirmation gate: approve positive candidates before feature linkage.

### Stage 5 — Link to SS2024 engineered features

Actions:

- confirm the SS2024 engineered-feature run exists;
- link candidates by `color_id`/NBS canonical ID, season, and year;
- verify one feature row per approved color grain;
- retain unlinked candidates for audit; and
- do not use `color_id` alone without season/year context if multiple seasons exist.

Expected outputs:

```text
stage5output_ss2024_editorial_feature_linkage_20261202.csv
stage5output_ss2024_editorial_unlinked_candidates_20261202.csv
```

Confirmation gate: approve linked `feature_id` values.

### Stage 6 — Prepare final ingestion file

Actions:

- create the exact `editorial_ground_truth` load shape;
- populate only approved positive labels;
- preserve `label_source`, `label_method`, `annotated_at`, and outcome-window notes;
- ensure one row per `feature_id`; and
- validate foreign-key and duplicate-key requirements.

Expected outputs:

```text
stage6output_ss2024_editorial_ground_truth_load_20261202.csv
stage6output_ss2024_editorial_ground_truth_load_validation_20261202.md
```

Confirmation gate: approve the final load file before ingestion.

### Stage 7 — Controlled database ingestion

Actions:

- create or use a dedicated editorial ingestion run;
- insert only the approved SS2024 rows;
- verify all `feature_id` values exist;
- verify no duplicate `feature_id` rows are introduced;
- verify SS2025 rows remain unchanged; and
- record the ingestion run and row counts.

Expected output:

```text
stage7output_ss2024_editorial_ground_truth_ingestion_20261202.md
```

Confirmation gate: final post-ingestion verification.

## 5. Label rules

- Confirmed article evidence within the approved outcome window may produce `editorial_label = 1`.
- Unverified dates, ambiguous mappings, and insufficient evidence remain audit-only.
- Absence of an article does not automatically produce `editorial_label = 0`.
- No combined editorial/retail target is created in this process.
- Editorial outcomes remain separate from `engineered_features` and are used only as post-forecast Y data.

## 6. Database constraints to respect

The current target table requires:

```text
feature_id
editorial_label
label_source
label_method
annotated_at
```

The table currently lacks explicit season/year and source-run columns. Therefore, season/year, outcome window, forecast cutoff, NBS mapping version, and source lineage must be preserved in `notes` or in the staging files unless the schema is deliberately extended in a separate approved change.

## 7. Recommendation on timing

Do not ingest SS2024 editorial rows yet. First complete Stages 0–4 and create the SS2024 engineered-feature run needed for Stage 5 linkage. Loading article positives without a valid SS2024 `feature_id` would weaken traceability and could attach outcomes to the wrong season.

## 8. Traceability

- Existing SS2025 editorial process: `docs/EDITORIAL_GROUND_TRUTH_FINAL_STAGING_AND_INGESTION_20261201.md`
- SS2024 source inventory: `files/stage0output_ss2024_source_coverage_inventory_20261202.md`
- SS2024 social ingestion run: `92f3694f-0159-462c-926f-088bd2e65a23`
- Target table: `public.editorial_ground_truth`
