# Stage 2 Output — SS2025 Editorial Coverage Decision

**Topic:** SS2025 Outcome Label Governance and Supervised Model Training  
**Stage:** 2 — Editorial coverage rule confirmation  
**Date:** 2026-12-04  
**Status:** COMPLETE — coverage decision only  
**Database writes:** None  
**Label generation:** None  
**Model training:** None

## 1. Decision

For this SS2025 exercise, the three verified in-window articles are approved as the complete editorial coverage universe:

1. Marie Claire;
2. Harper’s Bazaar Singapore; and
3. Who What Wear.

The decision is limited to the defined approved source set. It does not claim that every fashion-editorial article published worldwide was collected.

## 2. Coverage basis

| Measure | Result |
|---|---:|
| Approved articles | 3 |
| Article/color observations reviewed | 24 |
| Distinct observed NBS colors | 21 |
| Feature colors reviewed | 80 |
| Feature colors with editorial evidence | 5 |
| Feature colors absent from all approved articles | 75 |
| Unresolved NBS mappings in eligible observations | 0 |

All three approved articles have verified publication dates within the SS2025 outcome window of 2025-01-01 through 2025-07-31.

## 3. Approved negative-label rule

Within this defined source universe:

```text
Color present in at least one approved article
→ editorial_label = 1
```

```text
Color absent from all three approved articles
→ editorial_label = 0
```

```text
Unresolved NBS mapping, incomplete source review, or insufficient evidence
→ editorial_label = NULL
```

The `0` label means “not present in the approved editorial coverage set.” It does not mean that the color was absent from all editorial media worldwide.

## 4. Effect on the next stage

Stage 3 is authorized to generate a governed editorial label file for the frozen 80-row SS2025 feature run:

- 5 feature colors are positive-label candidates;
- 75 feature colors are negative-label candidates under the approved three-article coverage rule;
- unresolved or insufficient cases remain `NULL`.

Stage 3 must preserve the coverage scope, source list, outcome window, NBS reference version, and policy version in the output lineage.

## 5. Stage boundary

Stage 2 did not:

- assign `editorial_label` values;
- write to `editorial_ground_truth`;
- modify `engineered_features`;
- create retail labels;
- rerun feature engineering; or
- train a model.

## 6. Traceability

- Stage 0 scope freeze: `files/stage0output_ss2025_outcome_ml_scope_freeze_20261204.md`
- Stage 1 coverage audit: `files/stage1output_ss2025_editorial_coverage_audit_20261204.md`
- Stage 1 summary CSV: `files/stage1output_ss2025_editorial_coverage_audit_20261204.csv`
- Decision CSV: `files/stage2output_ss2025_editorial_coverage_decision_20261204.csv`
- Frozen outcome dataset: `files/stage3output_outcome_validation_dataset_20261202.csv`

### Revision notation — 2026-12-04

Stage 2 approved the three verified SS2025 articles as the complete editorial source universe for this exercise. This authorizes coverage-scoped negative-label generation in Stage 3 but does not establish global editorial-media completeness.
