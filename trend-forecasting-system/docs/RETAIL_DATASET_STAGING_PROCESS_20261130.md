# Retail Dataset NBS Alignment and Staging Process

## 1. Purpose

This document defines the technical process for validating the ingested retail dataset, aligning retail color text to the 267-color ISCC-NBS standard, classifying retail observations by forecast timing, and producing a validated retail dataset ready for downstream feature engineering and machine-learning use.

The retail process remains a separate staging process from editorial ground truth. For SS2025, its approved role is `Y`-side validation; whether it is combined with editorial ground truth into a composite target remains a separate downstream modeling decision.

Current workflow position:

Retail Stages 0 through 4 are complete for the revised Pantone-assisted crosswalk. The project deliverable is a validated, NBS-aligned retail dataset. For SS2025, the source dataset is declared to cover 2025-01-01 through 2025-07-31, while the records were scraped in 2026. The revised Stage 3 accepted 845 single-candidate terms, retained 2,855 multi-candidate terms as ambiguous, and held 77 terms for manual/no-match review. Revised Stage 4 published 136 NBS/SS2025 grains from 83,728 accepted retail color observations and retained 50,519 unresolved observations in a separate audit file.

Revision notation — 2026-11-30 23:08:41 PST:

- Retail tables are populated, but retail NBS alignment and temporal outcome classification are not yet complete.
- Stage 1 profiling found 212,047 products and 181,721 product-color rows. The source declares SS2025 coverage, but the database currently stores only 2026 scrape timestamps, not the observation-period field.
- Stage 2 produced 181,721 mapped/normalized rows: 47,474 exact NBS matches and 134,247 terms requiring controlled review.
- Stage 3 validated all populated NBS IDs against the 267-color reference: 0 invalid IDs; unresolved terms remain explicitly flagged.
- Stage 4 aggregated valid mappings at `iscc_nbs_number + season + year` and published the validated retail projection; unresolved rows were retained separately.
- The Pantone-assisted Stage 2 crosswalk was validated against the NBS reference; only single valid NBS candidates are eligible for the revised Stage 4 aggregation.
- `build_engineered_features.py` does not currently consume `retail_product_colors`.
- This document defines the planned staging process; it does not claim that the process is implemented or that retail data is already ready for model training.

## 2. Current retail sources

Current populated tables:

    public.retail_products
    public.retail_product_colors

Current observed row counts as of 2026-11-30:

    retail_products: 212,047
    retail_product_colors: 181,721

The row counts establish that retail data has been ingested. They do not establish that the data is NBS-aligned, time-valid, or ready for feature engineering.

## 3. Retail role in the ML architecture

Retail has two possible roles:

### 3.1 Pre-forecast retail input

Retail observations dated on or before the forecast cutoff may become `X` features, if the modeling decision explicitly includes them.

Examples:

    retail_product_count
    retail_retailer_count
    retail_assortment_share
    retail_first_seen_date
    retail_velocity
    retail_persistence

### 3.2 Post-forecast retail outcome

Retail observations after the forecast cutoff should normally be treated as outcome validation or as part of a governed `Y` target.

Examples:

    retail adoption presence
    retail assortment persistence
    retailer coverage
    product-count growth

For the current SS2025 validation exercise, retail is treated as post-forecast outcome evidence within the approved window of 2025-01-01 through 2025-07-31.

SS2025 retail observations from 2025-01-01 through 2025-07-31 must not enter `engineered_features` for the same SS2025 forecast; they are `Y`-side validation evidence. After validation, the NBS-aligned retail dataset can support features for a later or otherwise leakage-safe forecast.

## 4. Required retail data contract

The retail observation process should retain or derive the following fields:

    product_id
    retailer
    product_url
    product_category
    source_color_text
    normalized_color_term
    iscc_nbs_number
    iscc_nbs_level1
    iscc_nbs_level2
    iscc_nbs_level3
    nbs_mapping_status
    nbs_mapping_confidence
    nbs_mapping_version
    nbs_reference_version
    observation_date
    season
    year
    availability_status
    source_run_id

The raw retail color term must remain available even after NBS mapping.

## 5. Staging stages

### Stage 0 — Define scope and temporal policy

Confirm:

- target season and year;
- forecast cutoff;
- post-forecast outcome window;
- whether retail is an input feature, outcome validation source, or both by time period. For SS2025, the approved role is outcome validation (`Y`);
- required retailer and product categories;
- treatment of unavailable or discontinued products.

For SS2025, observations dated 2025-01-01 through 2025-07-31 are assigned to the retail outcome-validation scope (`Y`). They must not be used as same-forecast `X` features. Other observations require separate temporal classification before use.

Stage 0 exit criteria:

- SS2025 scope is defined;
- the 2025-01-01 through 2025-07-31 outcome window is recorded;
- same-forecast leakage policy is recorded.

### Stage 1 — Profile the data and create raw staging output

Profile both retail tables for:

- primary and foreign keys;
- product-to-color row grain;
- raw color fields;
- retailer fields;
- observation or scrape dates;
- product category;
- availability status;
- duplicate products and color rows;
- null and invalid values.

Stage 1 exit criteria:

- the table grain is documented;
- product/color lineage is preserved;
- date availability is known;
- the usable raw color field is identified;
- source rows and lineage are preserved;
- a staging status is assigned.

Add staging lineage:

    source_table
    source_row_identifier
    source_run_id
    staging_stage
    staging_status

Do not overwrite the original retail color text.

### Stage 2 — Normalize and map colors to NBS

Normalization rules include:

- lowercasing;
- trimming whitespace;
- standardizing punctuation and separators;
- preserving retailer-specific terms;
- separating compound expressions where appropriate;
- retaining the original source term.

Examples requiring care:

    soft mint
    chocolate brown
    ecru/ivory
    washed black
    metallic silver
    butter yellow

Use the following mapping sequence:

    source_color_text
    → normalized_color_term
    → exact canonical NBS name
    → approved color alias/crosswalk
    → candidate NBS colors
    → mapped, ambiguous, or unmapped status

Populate:

    iscc_nbs_number
    iscc_nbs_level1
    iscc_nbs_level2
    iscc_nbs_level3
    nbs_mapping_status
    nbs_mapping_confidence
    nbs_mapping_version
    nbs_reference_version

Rules:

- preserve raw retail color text;
- use `iscc_nbs_number` as the authoritative standard key;
- do not infer NBS identity from a retailer's numeric color ID;
- do not force ambiguous terms into a canonical color;
- retain mapping notes and source provenance.

### Stage 3 — Validate NBS alignment and apply temporal rules

Report:

- total retail color rows;
- unique raw color terms;
- exact matches;
- alias matches;
- ambiguous terms;
- unmapped terms;
- NBS IDs outside 1–267;
- null NBS mappings;
- mapping status by retailer;
- mapping status by product category.

Retail terms with high volume or broad semantic meaning require priority review. Examples include `neutral`, `multi`, `assorted`, `metallic`, `washed`, and `ecru`.

For each observation, derive:

    pre_forecast_input
    post_forecast_outcome
    outside_scope
    unknown_timing

The classification must use observation date, season/year, forecast cutoff, and outcome-window boundaries.

For SS2025, observations in the 2025-01-01 through 2025-07-31 window are `Y`-side validation evidence and must not be placed in `engineered_features` for the same forecast. Observations eligible for a later or otherwise leakage-safe forecast may be exposed as approved retail features.

### Stage 4 — Aggregate and publish the validated NBS-aligned retail dataset

Aggregate at:

    iscc_nbs_number + season + year

Recommended measures:

    product_count
    retailer_count
    category_count
    first_observed_date
    last_observed_date
    active_observation_days
    assortment_share
    availability_rate
    persistence_score
    retail_adoption_status

Retain links back to the underlying product and color observations.

Stage 4 is the endpoint of this retail staging scope. Before publishing the validated retail dataset for downstream feature engineering or ML, verify:

- every mapped NBS ID exists in the 267-color reference;
- raw text and source lineage are retained;
- observation dates are valid;
- no post-cutoff observation enters the feature vector;
- aggregation keys are unique;
- retailer/product duplication is controlled;
- ambiguous and unmapped rows are quantified;
- the temporal role is recorded in the model metadata;
- the final file is suitable for downstream feature engineering or ML use.

## 6. Expected outputs

Recommended staged outputs:

    stage1output_retail_profile_raw_staging_20261130
    stage2output_retail_nbs_normalized_mapped_20261130
    stage3output_retail_nbs_temporal_validation_20261130
    stage4output_retail_validated_publish_file_20261130

## 7. Current implementation gap

The current repository documents and stores retail source tables, but:

- the active feature builder does not consume `retail_product_colors`;
- the retail table has not yet been confirmed as fully NBS-mapped and time-valid;
- no retail-only or editorial-plus-retail target has been implemented in `train_trend_model.py`;
- retail data should not be added to `engineered_features` until NBS mapping, validation, and leakage-safe temporal filtering are complete.

## 8. Recommended sequence for this project

    scope policy
    → profile and raw staging
    → normalize and map colors to NBS
    → validate NBS alignment and apply temporal rules
    → final validated NBS-aligned retail dataset
    → downstream engineered-features or outcome-pipeline implementation
    → machine-learning model execution

## 9. Traceability

| Date | Event | Status |
|---|---|---|
| 2026-11-30 | Confirmed retail tables are populated. | Completed; counts documented |
| 2026-11-30 | Confirmed retail is not currently consumed by `build_engineered_features.py`. | Completed |
| 2026-11-30 | Created retail NBS alignment and temporal staging plan. | Completed |
| 2026-11-30 | Completed Retail Stage 0 scope and temporal policy. | Completed |
| 2026-11-30 | Completed Retail Stage 1 schema/profile and raw staging export. | Completed; 181,721 color rows; declared SS2025 period requires provenance field |
| 2026-11-30 | Profiled live retail schemas and raw terms. | Completed; scrape dates are 2026, source period is declared SS2025 |
| 2026-11-30 | Normalized retail terms and mapped exact matches to the 267-color NBS reference. | Completed; Stage 3 validation next |
| 2026-11-30 | Approved SS2025 retail outcome window: 2025-01-01 through 2025-07-31. | Completed; retail is a `Y`-side validation source |
| 2026-12-01 | Validated NBS coverage and applied the declared SS2025 temporal role. | Completed; 0 invalid IDs; Stage 4 next |
| 2026-12-01 | Classified all staged rows against the approved SS2025 window. | Completed; source-declared period |
| Future | Decide whether retail is also used in a composite target with editorial ground truth. | Pending; separate policy decision |
| 2026-12-01 | Aggregated and published the initial validated NBS-aligned retail dataset. | Superseded for Pantone-assisted unresolved-term mappings |
| 2026-12-01 | Validated Pantone-assisted NBS crosswalk. | Completed; Stage 4 rerun required |
| 2026-12-01 | Reran Stage 4 using accepted Pantone-assisted single-candidate mappings. | Completed; 136 NBS/SS2025 grains |
| Future | Use only leakage-safe retail observations in engineered features or model training. | Pending; downstream implementation |
