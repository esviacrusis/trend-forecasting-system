# Stage 1 Output — SS2025 Editorial Coverage Audit

**Topic:** SS2025 Outcome Label Governance and Supervised Model Training  
**Stage:** 1 — Editorial coverage audit  
**Date:** 2026-12-04  
**Status:** COMPLETE — audit output only  
**Database writes:** None  
**Model training:** None

## 1. Purpose

Audit the approved SS2025 editorial source against the frozen 80-row engineered-feature run before creating editorial negative labels.

## 2. Source coverage reviewed

The audit reused the previously staged SS2025 editorial source and the frozen outcome-validation dataset. The approved in-window editorial set contains:

| Measure | Result |
|---|---:|
| Approved verified articles | 3 |
| Publications | Marie Claire; Harper’s Bazaar Singapore; Who What Wear |
| Article/color observations | 24 |
| Distinct observed NBS colors | 21 |
| Outcome window | 2025-01-01 through 2025-07-31 |
| Feature rows reviewed | 80 |
| Unresolved NBS mappings in eligible observations | 0 |

All 24 eligible observations have valid NBS IDs that match the project’s 267-row `color_canonical` reference.

## 3. Linkage result

| Editorial coverage result | Rows |
|---|---:|
| Feature colors with qualifying editorial evidence | 5 |
| Feature colors absent from the approved article set | 75 |
| Negative labels created in Stage 1 | 0 |

The five linked feature colors remain eligible for:

```text
editorial_label = 1
```

The 75 absent feature colors are negative-label candidates only:

```text
editorial_label = 0
```

They may receive `0` only after Stage 2 confirms that the three articles constitute the approved and complete editorial coverage universe for this SS2025 exercise.

## 4. Coverage interpretation

The audit confirms that every article currently included in the approved source set was reviewed and that the eligible observations are in the approved outcome window.

It does not independently establish that these three articles represent every possible editorial source published during the SS2025 outcome period. Therefore, the audit distinguishes:

1. **complete review of the approved article set**; and
2. **complete coverage of the broader editorial universe**.

Only the first condition has been demonstrated by this stage.

## 5. Label decision at this stage

No negative labels were created in Stage 1.

Current status:

```text
5 linked colors → positive-label candidates
75 absent colors → negative-label candidates pending coverage approval
```

Unresolved or insufficient mappings would remain `NULL`; none were found among the 24 eligible observations in this audit.

## 6. Stage boundary

Stage 1 did not:

- assign `editorial_label = 0`;
- update the database;
- rerun `build_engineered_features.py`;
- retrain the proxy or supervised model; or
- modify the frozen 80-row feature run.

## 7. Next stage

Stage 2 will confirm the editorial coverage rule and determine whether the three verified articles are the complete approved coverage universe for assigning negative labels. If approved, Stage 3 will generate governed `editorial_label` values of `1`, `0`, or `NULL`.

## 8. Traceability

- Stage 0 scope freeze: `files/stage0output_ss2025_outcome_ml_scope_freeze_20261204.md`
- Source profile: `files/stage1output_editorial_ground_truth_source_profile_20261201.md`
- Article observations: `files/stage2output_editorial_ground_truth_article_observations_20261201.csv`
- Feature linkage: `files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv`
- Outcome-validation dataset: `files/stage3output_outcome_validation_dataset_20261202.csv`
- Detailed audit table: `files/stage1output_ss2025_editorial_coverage_audit_20261204.csv`

### Revision notation — 2026-12-04

Stage 1 reused existing SS2025 editorial staging artifacts and performed a coverage-only review. No labels, database rows, features, or models were changed.
