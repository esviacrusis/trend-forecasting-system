# Retail Part 2 Stage 0 Output — Outcome Scope and Policy Freeze

**Stage:** 0 — Scope and outcome-policy freeze  
**Execution date:** 2026-12-01  
**Status:** COMPLETE  
**Database writes:** None

## 1. Purpose

Freeze the scope and policy for converting the previously validated retail dataset into an outcome-side validation dataset for SS2025.

This stage does not repeat the completed retail NBS normalization work. It establishes the rules for the next outcome-linkage stages.

## 2. Approved scope

| Item | Approved value |
|---|---|
| Forecast season | Spring/Summer 2025 |
| Normalized season | Spring |
| Outcome observation window | 2025-01-01 through 2025-07-31 |
| Source collection/scrape year | 2026, retained separately |
| Canonical color reference | NBS-aligned `color_canonical` |
| Target engineered-feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Retail role | Post-forecast adoption validation (`Y`) |
| Feature role | Retail data is not inserted into `engineered_features` |

## 3. Prior retail staging carried forward

The following earlier retail staging work remains authoritative input for Part 2:

- NBS normalization;
- Pantone-assisted review;
- temporal validation;
- accepted publish-ready retail observations; and
- unresolved-color audit outputs.

The prior accepted output reported 83,728 NBS-mapped retail observations and 50,519 unresolved observations retained for review.

## 4. Frozen outcome policy

The initial retail outcome process will retain adoption metrics before assigning a label:

```text
retail_product_count
retail_observation_count
retail_distinct_retailer_count
retail_active_period_count
retail_adoption_score
retail_adoption_label
```

Initial label policy:

```text
validated in-window retail presence meeting the approved coverage rule
    → retail_adoption_label = 1

insufficient coverage
    → review / unresolved

absence from the available retail source
    → not automatically retail_adoption_label = 0
```

The minimum coverage rule will be defined in Stage 3 after Stage 1 coverage profiling and Stage 2 aggregation.

## 5. Frozen linkage policy

Retail outcome aggregates will be linked to engineered features using:

```text
color_id
season = Spring
year = 2025
run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

The observation year and collection year must remain separate throughout the process.

## 6. Stage 0 decisions

- Part 2 begins after the previously completed retail NBS staging.
- The approved retail outcome window is January 1–July 31, 2025.
- Retail remains outcome-side `Y` data.
- Retail data will not be added to the pre-forecast `engineered_features` table.
- NBS canonical `color_id` is the relational key.
- Insufficient coverage is retained separately.
- Negative retail labels are deferred until the coverage rule is approved.
- No database changes occurred in Stage 0.

## 7. Stage 0 exit criteria

Stage 0 is complete because:

- scope and dates are frozen;
- collection year is distinguished from observation year;
- the target feature run is identified;
- the NBS reference is identified;
- the retail outcome role is documented;
- the initial label policy is documented; and
- no tables or labels were changed.

## 8. Next stage

Proceed to **Stage 1 — Profile the validated retail package**.

Stage 1 will inspect the accepted retail output, confirm row/date/NBS coverage, and identify any records that must remain outside the outcome aggregation.

## 9. Traceability

- Part 2 specification: `docs/RETAIL_VALIDATION_DATASET_PART2_FINAL_STAGING_AND_OUTCOME_LINKAGE_20261201.md`
- Prior retail staging: `docs/RETAIL_DATASET_STAGING_PROCESS_20261130.md`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Canonical reference: `public.color_canonical`
- Source tables: `public.retail_products`, `public.retail_product_colors`

### Revision notation — 2026-12-01 23:59 PST

Part 2 Stage 0 froze the retail outcome window, collection-year treatment, NBS key, engineered-feature linkage, and positive-adoption policy. No data was changed.
