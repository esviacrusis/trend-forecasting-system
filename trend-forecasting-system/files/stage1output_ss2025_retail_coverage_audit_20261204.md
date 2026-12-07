# Stage 1 Output — SS2025 Retail Coverage Audit

**Chapter:** SS2025 Outcome-Based Model Completion and Validation  
**Part:** Part 1 — Complete Retail Negative-Label Coverage  
**Stage:** 1 — Coverage audit  
**Date:** 2026-12-04  
**Status:** COMPLETE WITH COVERAGE GAPS  
**Database writes:** None  
**Label generation:** None  
**Model training:** None

## 1. Purpose

Audit whether the existing SS2025 retail source provides complete approved retailer, product/category, and observation-date coverage required to assign `retail_adoption_label = 0`.

## 2. Coverage results

| Measure | Result |
|---|---:|
| Validated retail aggregate rows reviewed | 136 |
| Rows with valid NBS mappings | 136 |
| Rows within 2025-01-01 through 2025-07-31 | 136 |
| Rows linked to the frozen feature run | 40 |
| Unlinked outcomes retained for audit | 96 |
| Rows with product counts | 0 |
| Rows with retail adoption scores | 0 |
| Approved negative labels created | 0 |

## 3. Findings

### NBS and time coverage

- All 136 aggregate rows carry the validated Pantone-assisted single-candidate NBS mapping status.
- All 136 rows use the declared SS2025 outcome window of January 1–July 31, 2025.
- No NBS or date-window failure was found.

### Retailer and product coverage

- Aggregate retailer counts are present in the linkage outputs.
- A detailed approved retailer roster is not present in the current audit projection, so full retailer coverage cannot be independently confirmed.
- Product counts are blank for all 136 rows.
- Retail adoption scores are unavailable for all 136 rows.

Therefore, the current files demonstrate observed retail presence but do not prove complete retailer/product/category coverage for assigning non-adoption labels.

### Feature linkage

- 40 retail outcomes link to the frozen 80-row SS2025 feature run.
- 96 valid retail outcomes do not match a feature color in that run.
- The 96 unlinked rows are not negative outcomes and remain audit-only.

## 4. Coverage decision at Stage 1

Complete negative-label coverage is **not proven** at this stage.

The current data supports:

```text
observed qualifying retail presence → retail_adoption_label = 1
```

It does not yet support:

```text
no observed presence → retail_adoption_label = 0
```

because missing product-level information and the absence of a detailed retailer coverage roster prevent a defensible non-adoption conclusion.

## 5. Stage boundary

Stage 1 did not:

- create retail negative labels;
- change the 40 existing positive outcomes;
- convert the 96 unlinked outcomes into negatives;
- modify `engineered_features`;
- write to the database; or
- train a model.

## 6. Next stage

Proceed to **Stage 2 — Finalize the retail negative-label policy**.

Stage 2 must decide whether the current aggregate coverage is acceptable for a research-only negative-label rule or whether additional retailer/product coverage evidence is required. The recommended decision is to retain unresolved cases as `NULL` until coverage is demonstrated.

## 7. Traceability

- Stage 0 scope freeze: `files/stage0output_retail_negative_label_scope_20261204.md`
- Prior retail audit: `files/stage2output_outcome_ml_retail_audit_20261202.md`
- Linked outcomes: `files/stage4output_retail_feature_linkage_20261202.csv`
- Unlinked outcomes: `files/stage4output_retail_unlinked_outcomes_20261202.csv`
- Retail training handoff: `files/stage5output_retail_outcome_training_dataset_20261202.csv`
- Detailed audit table: `files/stage1output_ss2025_retail_coverage_audit_20261204.csv`

### Revision notation — 2026-12-04

Stage 1 confirmed NBS and outcome-window coverage but found insufficient evidence to declare complete retailer/product/category coverage. No negative labels were created.
