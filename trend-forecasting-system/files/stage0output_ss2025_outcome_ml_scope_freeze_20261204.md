# Stage 0 Output — SS2025 Outcome Label Governance and Supervised ML Scope Freeze

**Topic:** SS2025 Outcome Label Governance and Supervised Model Training  
**Stage:** 0 — Scope, label policy, and execution boundary confirmation  
**Date:** 2026-12-04  
**Status:** COMPLETE — planning and documentation only  
**Database writes:** None  
**Model training:** None  
**Feature rebuild:** None

## 1. Purpose

Freeze the SS2025 scope and label policy before auditing coverage and creating supervised-learning targets. This stage transitions the project from the completed proxy baseline toward separate editorial and retail outcome models.

## 2. Frozen input boundary

```text
Vogue + social media + Google Trends
        ↓
engineered_features = X
```

The existing SS2025 engineered-feature run remains frozen:

| Item | Value |
|---|---|
| Feature run ID | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Feature rows | 80 |
| Feature window | 2024-08-01 through 2024-11-30 |
| Outcome window | 2025-01-01 through 2025-07-31 |
| Canonical color reference | ISCC-NBS, NBS-SP-440, 267 colors |
| Existing model baseline | Proxy model `model3_rf_proxylabel_v2` |

Editorial and retail outcomes remain post-forecast `Y` data. They will not be added to `engineered_features` or used as same-window predictors.

## 3. Approved target structure

Editorial and retail outcomes remain separate:

```text
editorial_label          = Y-editorial
retail_adoption_label    = Y-retail
```

No combined `validated_high_impact_label` will be created at this stage.

The model-training workflow must run each target separately and must not use either outcome field as an input feature.

## 4. Approved editorial label policy

```text
One valid NBS mapping + complete review of all approved editorial articles
```

| Evidence condition | Label |
|---|---:|
| Color appears in at least one approved article | `editorial_label = 1` |
| Color is absent from every approved article after complete review | `editorial_label = 0` |
| Article coverage incomplete, mapping unresolved, or evidence insufficient | `editorial_label = NULL` |

“Not found” may become `0` only after the approved editorial article set has been completely reviewed.

## 5. Approved retail label policy

```text
Approved retailer + product/category + observation-date coverage complete
```

| Evidence condition | Label |
|---|---:|
| Qualifying retail presence found | `retail_adoption_label = 1` |
| Coverage complete and no qualifying retail presence found | `retail_adoption_label = 0` |
| Coverage incomplete, mapping unresolved, or source unavailable | `retail_adoption_label = NULL` |

The retail `0` rule applies only after the approved retailer, product/category, and observation-period coverage is complete.

## 6. Current baseline and constraints

The existing SS2025 outcome handoff contains:

| Target | Current positive rows | Current negative rows | Status |
|---|---:|---:|---|
| `editorial_label` | 5 | 0 | Negative-label audit required |
| `retail_adoption_label` | 40 | 0 | Negative-label audit required |

The existing supervised training code correctly blocks binary training when the selected target contains only one class. The proxy model remains the comparison baseline and will not be rerun during Stage 0.

## 7. Stage boundary

Stage 0 does not:

- create or backfill negative labels;
- run `build_engineered_features.py`;
- rerun the proxy model;
- train an editorial model;
- train a retail model;
- create a combined target;
- change the database; or
- modify `engineered_features`.

## 8. Next staged actions

| Next stage | Purpose |
|---|---|
| Stage 1 | Audit complete editorial article coverage |
| Stage 2 | Audit complete retail retailer/product/date coverage |
| Stage 3 | Generate governed `0/1/NULL` outcome labels |
| Stage 4 | Validate target classes, linkage, timing, and leakage boundaries |
| Stage 5 | Train editorial and retail models separately |
| Stage 6 | Compare supervised models with the existing proxy baseline |

## 9. Decision

Stage 0 is complete. The project may proceed to the editorial and retail coverage audits. No execution-side data or model changes were performed during this stage.

## 10. Traceability

- Previous outcome scope: `files/stage0output_outcome_validation_integration_scope_20261202.md`
- Negative-label policy review: `files/stage3output_outcome_ml_negative_label_policy_20261202.md`
- Governed outcome dataset: `files/stage4output_governed_outcome_training_dataset_20261202.md`
- Training implementation review: `files/stage6output_supervised_training_run_20261202.md`
- Existing proxy run: `files/proxy_model_run_bcd5e0bb_20261201.md`

### Revision notation — 2026-12-04

The editorial and retail negative-label rules were confirmed as coverage-based policies. This Stage 0 record supersedes the earlier positive-only execution boundary for planning purposes. The revised rules have not yet been applied to the SS2025 data; that work begins in later stages.
