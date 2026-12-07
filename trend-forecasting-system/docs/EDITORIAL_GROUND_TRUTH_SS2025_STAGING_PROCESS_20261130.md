# SS2025 Editorial Ground Truth Staging Process

## 1. Purpose

This document defines the editorial-ground-truth staging process for the SS2025 validation exercise. Its primary objective is to create and validate the editorial target label (`Y`) before feature engineering and model training.

The current primary reference is:

    /Users/eric/Downloads/Editorial_Trending_Colors_2023_2025_REVISED.xlsx

The previously used `editorial_ground_truth_ingest.csv` and its Stage 0/Stage 1 outputs are superseded for this workflow. They are not deleted, but they must not be combined with this workbook or treated as the current source of truth.

No database ingestion or production-table change is implied by this documentation update.

### Current workflow position

Stages 0 through 5 are complete. The workflow is currently ready for Stage 6, evidence aggregation and governed `editorial_label` assignment. The previous feature-linkage artifact created as “Stage 5” is retained for audit but is superseded by this corrected sequence.

## 2. Source and destination

### Primary reference source

Workbook:

    Editorial_Trending_Colors_2023_2025_REVISED.xlsx

Worksheet:

    Trending_Colors_by_Season

Workbook columns:

    Year
    Season
    Magazine
    Publish Date
    Date Verified
    Trending Colours Named
    Article Title
    URL

The workbook is an article-level evidence source. It is not expected to have the same structure as Vogue, social-media, or Google Trends files. Its purpose is to provide colors, publication evidence, article dates, titles, and URLs.

### Database destination

    public.editorial_ground_truth

Current destination columns:

    feature_id uuid
    editorial_label integer
    label_source text
    label_method text
    notes text
    annotated_at timestamptz

The destination requires a valid `feature_id` from `engineered_features` and accepts binary `editorial_label` values of 0 or 1.

## 3. Reference-file assessment

The revised workbook contains:

- 49 populated article rows;
- years 2023, 2024, and 2025;
- Spring and Fall seasons;
- 49 unique article URLs;
- 17 publications;
- fully populated values for all eight workbook columns in the populated rows.

The workbook is useful and aligned with the system because it supplies article-level editorial evidence that complements the other sources:

| Source | Evidence role |
|---|---|
| Vogue/runway files | Runway color observations |
| Social files | Post/image color observations |
| Google Trends files | Search-interest observations |
| Revised editorial workbook | Article-level editorial evidence |

The workbook is not directly loadable because:

- colors are free-text and may contain multiple terms in one cell;
- `feature_id` is absent;
- NBS numeric identifiers are absent;
- `editorial_label` is absent;
- article verification status is not uniformly confirmed;
- season labels require cohort review rather than blind conversion.

## 4. Editorial color-to-NBS feasibility and limitations

The revised workbook contains text color descriptions only. It does not provide measured RGB values, CIELAB coordinates, garment pixels, or visual color samples. Therefore, its NBS alignment is a semantic text-mapping exercise, not a direct perceptual color measurement.

The expected mapping process is:

    article color text
    → normalized color term
    → comparison with color_canonical names and approved aliases
    → candidate NBS colors
    → mapping status and confidence
    → approved iscc_nbs_number, if sufficiently supported

The comparison against `color_canonical` is a candidate-generation and governance step. It is not permission to assign the nearest-looking text match automatically. For example, `Butter Yellow` must not automatically become `Deep Yellowish Brown` merely because the names appear textually related.

Expected matchability:

- common terms such as `red`, `white`, `black`, `green`, `blue`, and `purple` have a higher likelihood of exact or straightforward alias matches;
- descriptive terms may require a controlled alias or contextual rule;
- fashion/editorial terms such as `Butter Yellow`, `Sunbeam`, `Mocha Mousse`, `Caffè Mocha`, `Lichen`, and `Tangerine Dream` may have multiple candidates or no defensible direct match;
- compound terms such as `Azure/Cerulean` must be split and assessed separately.

No overall match percentage should be assumed before a term-level coverage test is run. The coverage test must report:

    exact canonical matches
    approved alias matches
    ambiguous candidate matches
    unmapped terms

### Current limitations

1. **Text-only evidence:** article wording does not establish the physical color appearance of a garment or image.
2. **Limited lexicon support:** without a sufficiently governed `color_lexicon`, synonyms and fashion-specific names cannot be mapped consistently.
3. **No completed human review:** ambiguous mappings cannot currently be confirmed by an editorial or color expert.
4. **No reliable perceptual fallback:** CIEDE2000 should not be applied to a text term unless that term first receives a governed RGB/LAB coordinate.
5. **Potential label noise:** incorrect or incomplete NBS mappings can create false positive, false negative, or inconsistent editorial labels.

Accordingly, editorial records may be used as provisional evidence, but they must not be described as fully authoritative NBS ground truth until mapping coverage and review quality are established.

## 5. SS2025 scope assessment

For this validation exercise, use:

    Year = 2025
    Season = Spring

The reviewed SS2025 subset contains:

- 6 article rows;
- 6 unique article URLs;
- 5 rows marked `Date Verified = yes`;
- 1 row marked `Date Verified = no`;
- publication dates from 2025-01-29 through 2025-02-23.

The 2025 Fall rows are excluded from the SS2025 cohort. Some Fall rows discuss Fall 2025 or Spring/Summer 2026 and must remain separate.

The workbook's `Season` field is the initial filter, but article title and URL should also be reviewed because an article's fashion-show season may differ from the workbook season label.

## 6. NBS and identifier rules

The authoritative color standard is the controlled 267-color ISCC-NBS reference, version `NBS-SP-440`.

For each article/color evidence record:

    raw editorial color term
    → normalized term
    → controlled alias/crosswalk
    → iscc_nbs_number
    → canonical color relationship

Rules:

- Preserve the original text in `source_color_text`.
- Split multiple colors into separate evidence records.
- Preserve article URL, title, publication, and date on every split evidence record.
- Use `iscc_nbs_number` as the authoritative NBS key.
- Do not infer an NBS number from text similarity without a controlled mapping decision.
- Preserve the exact NBS reference artifact and version used for the staging run.

## 7. Staging stages

### Stage 0 — Define scope and label policy

Confirm:

- `Year = 2025` and `Season = Spring`;
- the forecast cutoff;
- the post-forecast outcome window;
- the minimum editorial evidence threshold;
- treatment of the one unverified article;
- treatment of colors with no qualifying evidence.

No forecast cutoff or outcome-window dates are present in the workbook. They must be confirmed before final label assignment and ingestion.

### Stage 1 — Extract the SS2025 article rows

Select rows where:

    Year = 2025
    Season = Spring

Preserve all workbook fields and add lineage fields such as:

    source_file
    source_sheet
    source_row_number
    staging_stage
    staging_status

Expected result:

    6 article rows
    6 unique URLs

Stage 1 output:

    files/stage1output_editorial_ground_truth_ss2025_revised_workbook_20261130.csv

The output preserves the eight workbook columns and adds `source_file`, `source_sheet`, `source_row_number`, `staging_stage`, and `staging_status`. It contains five verified and one unverified article rows.

The unverified article remains in staging with its verification status; it is not silently removed or promoted to confirmed evidence.

### Stage 2 — Normalize article and color terms

Actions:

- standardize publication names;
- convert dates to ISO format;
- preserve the original article title and URL;
- split comma-, slash-, plus-, and parenthetical color expressions where appropriate;
- create one evidence row per article/color term;
- preserve the source term and source-row lineage.

Examples in the SS2025 subset include compound terms such as:

    Sunbeam (Butter Yellow)
    Azure/Cerulean
    Caffè Mocha (Mocha Mousse)
    Bubblegum Pink + Army Green

Normalization must not erase the original wording.

Stage 2 output:

    files/stage2output_editorial_ground_truth_ss2025_terms_normalized_20261130.csv

The output contains 38 normalized evidence-term rows from the six articles and retains the original `Trending Colours Named` field, source term, normalized term, term sequence, and split method. It contains 36 unique normalized terms.

### Stage 3 — Map terms to NBS

Compare each normalized term against `color_canonical.canonical_name` and the approved alias/crosswalk vocabulary. Generate candidate NBS matches before assigning a final mapping.

Each term must receive one of these statuses:

    mapped_exact
    mapped_alias
    ambiguous
    unmapped
    not_reviewed

Only exact or sufficiently supported alias matches may receive an approved NBS ID. Ambiguous and unmapped terms remain in the evidence file and are excluded from authoritative NBS aggregation.

For approved mappings, add:

    iscc_nbs_number
    iscc_nbs_level1
    iscc_nbs_level2
    iscc_nbs_level3
    nbs_mapping_status
    nbs_mapping_confidence
    nbs_mapping_version
    nbs_reference_version

Terms that require interpretation, such as `Butter Yellow`, `Cerulean`, `Lichen`, or `Mocha Mousse`, require an explicit alias decision. Unresolved terms are quarantined for review. Textual similarity alone is not sufficient evidence for approval.

Stage 3 output:

    files/stage3output_editorial_ground_truth_ss2025_terms_nbs_candidates_20261130.csv

The initial exact-name pass produced 38 term records:

    mapped_exact: 2 (`Deep brown`, `White`)
    not_reviewed: 36

The initial exact-only output is retained as an audit artifact. It has been superseded by the validation-workbook update below.

A human-review CSV was prepared for ten representative unresolved terms:

    files/editorial_nbs_human_evaluator_review_10_terms_20261130.csv

It provides three NBS candidate options with canonical names and actual hex/LAB values for each term, plus four evaluator decision and notes fields. Evaluator decisions remain blank until human review is completed.

The complete evaluator artifact is:

    files/editorial_nbs_human_evaluator_review_all_36_terms_20261130.csv

It contains all 36 unique normalized terms, representing 38 source occurrences, three NBS candidate options per term, actual NBS names and color values, source article context, and four evaluator decision/notes sets. The earlier ten-term evaluator file is retained as a subset artifact and is superseded by the complete 36-term file for manual evaluation.

Updated Stage 3 output using the revised validation workbook:

    files/stage3output_editorial_ground_truth_ss2025_terms_nbs_validated_20261130.csv

Updated mapping status across the 38 term records:

    mapped_exact: 2
    mapped_alias: 13
    ambiguous: 23
    not_reviewed: 0

All 38 records now carry an NBS ID, NBS description, source article URL, Pantone URL where supplied, validation status, and mapping notes. The mappings remain provisional because the Pantone-to-NBS relationship is a semantic equivalent rather than an exact spectral conversion. The supplied validation file is now the accepted mapping authority for this staging run; evaluator review is not required.

### Stage 4 — Review evidence quality and cohort validity

Review:

- publication;
- article title;
- article URL;
- publish date;
- `Date Verified` status;
- color-term split;
- NBS mapping;
- duplicate or corroborating article evidence;
- whether the article actually supports SS2025 rather than another fashion season.

The one SS2025 row marked `Date Verified = no` remains unconfirmed until reviewed. It may be retained as provenance but must not automatically support a confirmed positive label.

Stage 4 output:

    files/stage4output_editorial_ground_truth_ss2025_evidence_review_20261130.csv

The evidence review contains 38 term records:

    ready_for_manual_evaluator_review: 26
    review_required_season_context: 4
    review_required_unverified: 8

All 38 records have valid NBS IDs in the 1–267 range and source URLs. No editorial labels were assigned.

### Stage 5 — Accept the supplied NBS mapping

The supplied complete validation workbook is the governing editorial-to-NBS mapping source for this staging run:

    Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx

The four-evaluator review step is cancelled. The supplied NBS equivalent, NBS ID, description, Pantone reference, source URL, and validation status are accepted as mapping evidence. The original validation status remains preserved so that inferred, approximate, metallic, and semantic limitations remain visible.

Stage 5 output:

    files/stage5output_editorial_ground_truth_nbs_mapping_accepted_20261130.csv

Stage 5 result:

    accepted evidence records: 38
    unique editorial terms: 36
    unique NBS IDs: 29
    eligible for Stage 6 label assignment: 26
    held for evidence/cohort review: 12

Stage 5 accepts the color mapping only. It does not assign `editorial_label`, create `feature_id`, or ingest into the database.

### Stage 6 — Aggregate evidence and assign governed labels

Aggregate article/color evidence by the approved editorial feature grain:

    selected iscc_nbs_number + season + year

Preserve evidence counts, article URLs, publications, dates, verification status, and the accepted supplied-mapping status.

Candidate positive rule:

    editorial_label = 1

Only when one or more valid, confirmed, in-window article records support the mapped NBS color.

Candidate negative rule:

    editorial_label = 0

Only when the outcome window was adequately observed and no qualifying evidence was found.

If coverage or verification is insufficient, retain the record as review/unknown in staging and do not force it into the binary destination table.

Stage 6 output:

    files/stage6output_editorial_ground_truth_labels_ss2025_20261130.csv

Stage 6 result:

    aggregated feature grains: 29
    positive label candidates: 21
    unknown/held grains: 8
    negative labels assigned: 0

The source provides positive editorial evidence but does not provide a reliable negative-control set. Therefore, no `editorial_label = 0` values are assigned at this stage.

### Stage 7 — Prepare the editorial_ground_truth candidate file

This is the primary editorial-ground-truth output before relational linkage. It should contain one candidate label per approved feature grain and at least:

    iscc_nbs_number
    season
    year
    editorial_label
    label_source
    label_method
    notes
    evidence_count
    consensus_status

This candidate file represents the editorial target (`Y`). It can be reviewed independently from the `engineered_features` calculation.

Stage 7 output:

    files/stage7output_editorial_ground_truth_candidate_ss2025_20261130.csv

The candidate file contains 29 NBS/season/year rows, including 21 positive label candidates and 8 held-unknown rows. `feature_id` remains blank and all rows are marked not ready for database load until Stage 8 reconciliation.

### Stage 8 — Reconcile feature IDs, validate, and ingest

Only after the editorial-ground-truth candidate file is approved should it be joined to `engineered_features` using:

    iscc_nbs_number + season + year

Then populate:

    editorial_ground_truth.feature_id

The final database-load projection must contain at least:

The database-load projection must contain at least:

    feature_id
    editorial_label
    label_source
    label_method
    notes
    annotated_at

Retain these audit fields in the staging or companion evidence file:

    source_file
    source_sheet
    source_row_number
    source_color_text
    iscc_nbs_number
    iscc_nbs_level1
    iscc_nbs_level2
    iscc_nbs_level3
    Magazine
    Publish Date
    Date Verified
    Article Title
    URL
    coverage_status
    evidence_count

Before loading `public.editorial_ground_truth`, verify:

- every `feature_id` exists in `engineered_features`;
- every `feature_id` is unique;
- every label is 0 or 1;
- every positive label has confirmed supporting evidence;
- the unverified article is excluded from confirmed labels unless resolved;
- all NBS mappings resolve to the approved 267-color reference;
- article dates satisfy the temporal policy;
- source lineage is retained;
- no future or post-window evidence is used improperly.

Only after validation passes should the final projection be ingested.

Stage 8 outputs:

    files/stage8output_editorial_ground_truth_load_projection_20261130.csv
    files/stage8output_editorial_ground_truth_load_validation_20261130.md

Stage 8 validation result:

    positive load candidates: 21
    held rows excluded: 8
    feature IDs populated: 0
    load status: blocked_missing_feature_id
    database ingestion: not performed

The projection is structurally prepared, but ingestion is blocked until each positive candidate is reconciled to an existing `engineered_features.feature_id`.

## 8. Existing implementation versus approved reference

| Area | Previous documentation | Approved current position |
|---|---|---|
| Primary source | Aggregated CSV | Revised Excel workbook |
| Source grain | One row per color/season/year | One row per article |
| SS2025 scope | 183 CSV rows | 6 Spring 2025 article rows |
| Color representation | Pre-mapped NBS hierarchy | Free-text editorial terms requiring mapping |
| Article evidence | Aggregated fields | Individual title, URL, publication, and date |
| Feature linkage | No `feature_id` | Still pending |
| Label representation | Candidate 0/1 labels | Labels must be derived after evidence review |
| Database load | Not ready | Not ready until normalization, mapping, linkage, and validation |

## 9. Loader compatibility

The existing loader was designed around workbook-style fields such as `Title`, `Date`, `Colors Mentioned`, `Styles/Trends Mentioned`, and `URL`. The revised workbook uses different headers:

    Year
    Season
    Magazine
    Publish Date
    Date Verified
    Trending Colours Named
    Article Title
    URL

Therefore, the revised workbook requires a source adapter or staging transformation before use by the existing loader. This documentation update does not modify the loader.

## 10. Traceability trail

| Date | Event | Status |
|---|---|---|
| 2026-11-30 | Reviewed `editorial_ground_truth_ingest.csv`. | Superseded |
| 2026-11-30 | Created CSV-based Stage 0 and Stage 1 artifacts. | Superseded; retained for audit only |
| 2026-11-30 | Reviewed `Editorial_Trending_Colors_2023_2025_REVISED.xlsx`. | Completed |
| 2026-11-30 | Confirmed the workbook has 49 populated article rows and 49 unique URLs. | Completed |
| 2026-11-30 | Confirmed the SS2025 subset is 6 Spring 2025 rows. | Completed |
| 2026-11-30 | Confirmed 5 verified and 1 unverified SS2025 article rows. | Completed |
| 2026-11-30 | Changed this document's primary reference to the revised workbook. | Completed |
| 2026-11-30 | Documented text-only NBS mapping feasibility, candidate comparison, and limitations. | Completed; provisional mapping only |
| 2026-11-30 | Completed Stage 0 scope, evidence, NBS, temporal, and candidate-label policy for the revised workbook. | Completed; cutoff and outcome window remain pending confirmation |
| 2026-11-30 | Extracted the six SS2025 article rows and added source lineage. | Completed; five verified and one unverified |
| 2026-11-30 | Normalized and split the six SS2025 article color fields. | Completed; 38 term rows, 36 unique normalized terms |
| 2026-11-30 | Ran the initial exact canonical-name NBS mapping pass. | Completed; 2 mapped exact, 36 not reviewed |
| 2026-11-30 | Prepared a four-evaluator review CSV for ten representative unresolved terms. | Superseded; evaluator review cancelled |
| 2026-11-30 | Updated Stage 3 with the complete revised NBS validation workbook. | Completed; 2 exact, 13 alias-supported, 23 ambiguous, 0 not reviewed |
| 2026-11-30 | Prepared the complete four-evaluator review CSV for all 36 unique terms. | Superseded; evaluator review cancelled |
| 2026-11-30 | Completed Stage 4 evidence and cohort review. | Completed; 26 ready, 4 season-context review, 8 unverified review |
| 2026-11-30 | Prepared the earlier feature-linkage artifact before the sequence was corrected. | Superseded; retained for audit only |
| 2026-11-30 | Accepted the supplied 36-term NBS mapping and completed Stage 5. | Completed; 38 records, 36 terms, 26 eligible for labeling |
| 2026-11-30 | Aggregated evidence and assigned Stage 6 editorial-label candidates. | Completed; 29 grains, 21 positive candidates, 8 held, 0 negatives |
| 2026-11-30 | Produced the Stage 7 editorial_ground_truth candidate file. | Completed; 29 rows, 21 positive candidates, 8 held, 0 feature IDs |
| 2026-11-30 | Completed Stage 8 validation and prepared the load projection. | Blocked; 21 candidates lack `feature_id`, ingestion not performed |

## 11. Final recommendation

Use `Editorial_Trending_Colors_2023_2025_REVISED.xlsx` as the sole primary editorial reference for the next staging run. Use only the six rows where `Year = 2025` and `Season = Spring` for the SS2025 cohort.

Retain the prior CSV-based artifacts for audit history, but do not combine them with the revised workbook.

The approved transition is:

    revised editorial workbook
    → SS2025 article-row filter
    → article/color normalization
    → NBS mapping
    → evidence and cohort review
    → accepted supplied NBS mapping
    → evidence aggregation and governed label assignment
    → editorial_ground_truth candidate file
    → engineered_features reconciliation
    → final validation and load projection
    → editorial_ground_truth ingestion

No database ingestion has occurred as a result of this documentation update.

Because the source contains text color names only, lacks a sufficiently governed lexicon, and does not currently have completed human review, the resulting editorial NBS mappings must be treated as provisional until exact/alias coverage, ambiguous terms, and unmapped terms have been measured and reviewed.
