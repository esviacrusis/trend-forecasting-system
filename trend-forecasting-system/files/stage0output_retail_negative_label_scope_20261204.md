# Stage 0 Output — SS2025 Retail Negative-Label Scope Freeze

**Chapter:** SS2025 Outcome-Based Model Completion and Validation  
**Part:** Part 1 — Complete Retail Negative-Label Coverage  
**Stage:** 0 — Scope freeze  
**Date:** 2026-12-04  
**Status:** COMPLETE — scope and policy baseline only  
**Database writes:** None  
**Model training:** None

## 1. Purpose

Freeze the retail scope and baseline before auditing whether the available retailer, product, category, and date coverage is sufficient to create retail negative labels.

## 2. Frozen scope

| Item | Approved value |
|---|---|
| Cohort | Spring/Summer 2025 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Source collection year | 2026 scrape; retained as collection metadata only |
| Feature run ID | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Feature rows | 80 |
| Canonical color reference | ISCC-NBS, NBS-SP-440, 267 colors |
| Retail target field | `retail_adoption_label` |
| Existing proxy | Preserved as the comparison baseline |

The declared retail observation period, not the 2026 scrape timestamp, determines SS2025 outcome eligibility.

## 3. Current retail baseline

| Baseline item | Current status |
|---|---:|
| Validated retail NBS/SS2025 source grains | 136 |
| Linked retail outcomes in the frozen feature run | 40 |
| Unlinked retail outcomes retained for audit | 96 |
| Current positive retail labels | 40 |
| Current approved retail negative labels | 0 |
| Current unresolved/unknown cases | Not yet finalized by coverage audit |

The 40 existing retail positives remain preserved. The 96 unlinked outcomes remain audit records and are not automatically converted to negatives.

## 4. Label policy baseline

The working policy for Part 1 is:

```text
Qualifying retail presence during complete approved coverage
→ retail_adoption_label = 1
```

```text
No qualifying presence after complete approved retailer,
product/category, and date coverage
→ retail_adoption_label = 0
```

```text
Incomplete coverage, unavailable source, or unresolved NBS mapping
→ retail_adoption_label = NULL
```

Stage 1 must determine whether the coverage conditions are actually satisfied. Stage 0 does not create `0` labels.

## 5. Execution boundary

Stage 0 does not:

- create or update retail labels;
- modify `engineered_features`;
- rerun `build_engineered_features.py`;
- train a retail model;
- modify the editorial model;
- ingest new database rows; or
- create a combined editorial/retail target.

## 6. Next stage

Proceed to **Stage 1 — Retail coverage audit**.

Stage 1 will verify the approved retailer, product/category, and observation-date coverage and identify which feature colors are eligible for a governed negative-label decision.

## 7. Traceability

- Retail staging process: `docs/RETAIL_DATASET_STAGING_PROCESS_20261130.md`
- Retail outcome scope: `files/stage0output_retail_outcome_scope_policy_20261201.md`
- Retail outcome audit: `files/stage2output_outcome_ml_retail_audit_20261202.md`
- Retail feature linkage: `files/stage4output_retail_feature_linkage_20261202.md`
- Frozen feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-04

Part 1 begins with a retail scope freeze. Existing positive outcomes and unlinked audit rows are preserved; no negative labels are created until coverage is audited and approved.
