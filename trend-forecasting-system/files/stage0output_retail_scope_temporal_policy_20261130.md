# Retail Stage 0 Output — Scope and Temporal Policy

## Execution status

    stage: 0
    status: complete
    executed_at: 2026-11-30
    database_written: no

## 1. Approved retail sources

    public.retail_products
    public.retail_product_colors

Observed row counts:

    retail_products: 212,047
    retail_product_colors: 181,721

These counts confirm that retail data exists. They do not yet confirm NBS alignment, date completeness, or ML readiness.

## 2. Approved scope

Initial validation cohort:

    season: SS
    year: 2025

Retail outcome window:

    2025-01-01 through 2025-07-31

Retail role:

    Y-side validation outcome for SS2025

Retail records must be assigned to the SS2025 cohort only when season/year can be established from observation metadata, product metadata, collection metadata, or a documented derivation rule.

Records without reliable season/year context remain outside the validated cohort until reviewed.

## 3. Temporal policy

The retail workflow must classify every observation relative to the forecast cutoff and the approved SS2025 outcome window:

    pre_forecast_input
    post_forecast_outcome
    outside_scope
    unknown_timing

Rules:

- Retail observations within 2025-01-01 through 2025-07-31 are SS2025 outcome evidence and contribute to `Y` validation.
- These retail outcome observations must not enter `engineered_features` for the SS2025 forecast.
- Retail observations outside the approved outcome window are excluded or separately classified.
- Unknown-timing observations remain excluded from both authoritative feature and outcome calculations until resolved.
- The forecast cutoff is not established in Stage 0; the SS2025 outcome window is explicitly fixed at 2025-01-01 through 2025-07-31.

## 4. Retail role decision

For the current SS2025 exercise, retail is explicitly treated as a post-forecast validation outcome (`Y`). The approved outcome window is 2025-01-01 through 2025-07-31.

Possible target roles remain:

    editorial-only target
    retail-only target
    editorial-plus-retail composite target

The current retail role is validation of the editorial/forecast outcome. A retail-only or editorial-plus-retail composite label requires a separate explicit policy decision.

## 5. Required data fields to verify in Stage 1

Stage 1 must confirm whether the retail tables contain or can derive:

    product_id
    retailer
    product_url
    product_category
    source_color_text
    observation_date
    season
    year
    availability_status
    source_run_id

NBS fields are expected to be added or validated later:

    iscc_nbs_number
    iscc_nbs_level1
    iscc_nbs_level2
    iscc_nbs_level3
    nbs_mapping_status
    nbs_mapping_confidence
    nbs_mapping_version
    nbs_reference_version

## 6. Stage 0 exit criteria

| Check | Result |
|---|---|
| Retail source tables identified | Pass |
| Current row counts recorded | Pass |
| SS2025 scope defined | Pass: SS + 2025 |
| Pre-/post-forecast policy defined | Pass |
| Retail target role identified | Pass: Y-side validation outcome |
| Forecast cutoff confirmed | Pending; not required to define the approved retail outcome window |
| Outcome window confirmed | Pass: 2025-01-01 through 2025-07-31 |
| Retail schema fields verified | Pending Stage 1 |
| NBS mapping coverage verified | Pending Stage 2/3 |
| Database changes performed | No |

## Stage 0 decision

Proceed to Stage 1 for live schema and data profiling. Treat retail observations from 2025-01-01 through 2025-07-31 as SS2025 `Y`-side validation evidence, not as `engineered_features` inputs.
