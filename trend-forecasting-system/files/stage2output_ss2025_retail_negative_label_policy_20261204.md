# Stage 2 Output — SS2025 Retail Negative-Label Policy

**Chapter:** SS2025 Outcome-Based Model Completion and Validation  
**Part:** Part 1 — Complete Retail Negative-Label Coverage  
**Stage:** 2 — Negative-label policy confirmation  
**Date:** 2026-12-04  
**Status:** COMPLETE — policy finalized; negative labels not authorized for current data  
**Database writes:** None  
**Label generation:** None  
**Model training:** None

## 1. Governing policy

The retail negative-label rule is confirmed as:

```text
retail_adoption_label = 0
```

may be assigned only when all of the following are true:

1. the color has a valid NBS mapping;
2. the approved retailer roster has been fully covered;
3. the approved product/category scope has been fully covered;
4. the full observation period has been reviewed; and
5. no qualifying retail presence was found.

If any requirement is not satisfied:

```text
retail_adoption_label = NULL
```

## 2. Current SS2025 decision

The policy is **not activated to create negative labels** for the current SS2025 data because Stage 1 found:

- product counts missing for all 136 retail aggregate rows;
- no detailed approved retailer roster in the current audit projection;
- no retail adoption score;
- 96 valid retail outcomes unlinked to the selected feature run.

The current label state remains:

| Label | Current count | Decision |
|---|---:|---|
| `retail_adoption_label = 1` | 40 | Preserve as provisional positive presence |
| `retail_adoption_label = 0` | 0 | Do not create |
| `retail_adoption_label = NULL` | Coverage-dependent | Use for incomplete or unresolved cases |

## 3. Treatment of unlinked outcomes

The 96 unlinked retail outcomes are not negative outcomes. They may represent colors present in retail but absent from the selected runway feature population. They remain in the audit file and must not be converted into `0` labels.

## 4. Effect on machine learning

Retail binary model training remains blocked because the current retail target contains only class `1`.

The existing editorial model and proxy baseline remain unchanged. No combined editorial/retail target is created.

## 5. Requirements to activate retail negatives later

Before assigning retail `0` labels, the project must obtain or document:

- the approved retailer roster;
- covered product categories;
- product-level or equivalent coverage evidence;
- the complete January 1–July 31, 2025 observation period;
- treatment of unavailable products and unmapped colors; and
- a versioned completeness record.

## 6. Stage boundary

Stage 2 did not:

- generate negative labels;
- modify the 40 positive retail outcomes;
- convert the 96 unlinked outcomes;
- modify `engineered_features`;
- write to the database; or
- train a retail model.

## 7. Next stage

Proceed to **Stage 3 — Generate the governed retail label file**.

Under the current evidence, Stage 3 should preserve the 40 positive labels and keep insufficient or unlinked cases as `NULL` or audit-only. It should not manufacture retail negatives.

## 8. Traceability

- Stage 0 scope freeze: `files/stage0output_retail_negative_label_scope_20261204.md`
- Stage 1 audit: `files/stage1output_ss2025_retail_coverage_audit_20261204.md`
- Prior retail audit: `files/stage2output_outcome_ml_retail_audit_20261202.md`
- Policy CSV: `files/stage2output_ss2025_retail_negative_label_policy_20261204.csv`

### Revision notation — 2026-12-04

The coverage-based negative-label rule was finalized. The rule is not authorized for execution on the current SS2025 retail source because completeness evidence is insufficient.
