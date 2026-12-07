# Chapter 4 — Part 1 — Stage 2

## Confirm Retail Exclusion from the SS2026 Input Path

**Execution structure:** Chapter 4 → Part 1 → Stage 2  
**Date:** 2026-12-04  
**Status:** Instructions prepared for approval; not executed  
**Source scope reference:** `Vogue_Images_Color_Ext_prominence_vogue-ss2026-20261203_filtered_v2_reconciled_with_prominence.csv`

## 1. Purpose

This Stage formally confirms that retail is not available as an approved SS2026 outcome dataset and must not be included in the SS2026 `engineered_features` input path.

The new reconciled Vogue file is used only to confirm the SS2026 prediction-input scope. It remains a pre-forecast `X` source. It does not convert retail into a feature and does not create a retail outcome.

```text
SS2026 reconciled Vogue + Instagram + Twitter/X + Google Trends
        → engineered_features = X
        → editorial validation = active Y path
        → retail validation = deferred
```

## 2. Confirmed policy

| Item | Decision |
|---|---|
| SS2026 Vogue file | Pre-forecast runway input `X` |
| SS2026 Instagram | Pre-forecast social input `X`, subject to signal readiness |
| SS2026 Twitter/X | Pre-forecast social input `X`, subject to signal readiness |
| SS2026 Google Trends | Pre-forecast search input `X`, subject to signal readiness |
| SS2026 editorial validation | Post-forecast outcome `Y`, active validation path |
| SS2026 retail dataset | Not available as an approved outcome dataset |
| Retail in SS2026 `engineered_features` | Excluded |
| Retail model evaluation for SS2026 | Deferred |
| Combined editorial/retail outcome | Not created |

## 3. Scope evidence from the new Vogue file

The new file contains:

- 4,227 SS2026 rows;
- 19 brands;
- 1,042 look/image identities;
- populated source and simulated lineage keys;
- populated prominence values; and
- NBS-aligned color fields.

These fields establish the runway input scope. They do not provide retail adoption observations and must not be interpreted as retail evidence.

## 4. Stage 2 approval substages

### Substage A — Confirm the outcome inventory

Review the currently approved SS2026 outcome sources.

**Expected decision:** editorial validation is available; no approved SS2026 retail outcome dataset is available.

**Evidence to retain:** outcome inventory note and source manifest.

### Substage B — Confirm feature exclusion

Verify that the SS2026 feature build will use only pre-cutoff inputs:

- Vogue/runway features;
- Instagram platform signals;
- Twitter/X platform signals, if available; and
- Google Trends signals.

The feature build must not include:

- retail product presence;
- retail product color counts;
- retail adoption labels;
- retail coverage fields; or
- post-cutoff retail observations.

**Expected decision:** retail is excluded from `engineered_features`.

### Substage C — Confirm the active outcome path

Confirm that SS2026 predictions will be evaluated against editorial validation only.

**Expected decision:** `editorial_label` is the active SS2026 outcome target; retail adoption is not a current SS2026 evaluation target.

### Substage D — Record deferred retail work

Document the conditions required to reopen retail validation:

- an approved SS2026 retail source;
- an outcome observation window;
- retailer and product coverage;
- NBS-aligned color mapping;
- complete positive/negative coverage policy; and
- linkage to the SS2026 prediction run.

**Expected decision:** retail remains deferred without blocking editorial-only prediction evaluation.

## 5. Acceptance criteria

- [ ] The new Vogue file is confirmed as an SS2026 `X` source only.
- [ ] Retail is explicitly marked unavailable for SS2026 outcome validation.
- [ ] Retail fields are excluded from the SS2026 feature-build contract.
- [ ] Editorial validation is confirmed as the active `Y` path.
- [ ] No combined editorial/retail outcome is created.
- [ ] The retail model is not presented as SS2026-validated.
- [ ] Deferred retail requirements are documented.
- [ ] No source file, database table, or prediction record is modified during this Stage.

## 6. Expected Stage 2 output

```text
stage2output_ch4_part1_ss2026_retail_exclusion_decision_20261204.md
```

The output should contain the approved retail-exclusion decision, the active editorial-only outcome policy, and the deferred retail requirements.

## 7. Approval gate

Approval of this instruction authorizes the read-only confirmation and documentation of the retail exclusion policy. It does not authorize:

- Vogue ingestion;
- feature construction;
- editorial ingestion;
- retail ingestion;
- model training; or
- model prediction generation.

## Execution record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 1 — SS2026 Scope and Leakage Freeze
Stage: Stage 2 — Confirm retail exclusion from the SS2026 input path
Status: Instructions prepared for approval; not executed
Next action: Await approval to execute the Stage 2 confirmation
```
