# Stage 2 Retail Outcome Audit

**Execution date:** 2026-12-02  
**Status:** Complete; audit output only

## Purpose

Audit the retail outcome source before it is used as a supervised-learning target. The audit checks NBS mapping, the SS2025 outcome window, feature linkage, and whether the available fields support a true adoption score or negative label.

## Source profile

| Measure | Result |
|---|---:|
| Validated retail aggregate rows reviewed | 136 |
| Distinct NBS IDs | 136 |
| Rows linked to selected feature run | 40 |
| Rows retained as unlinked audit-only | 96 |
| NBS checks passed | 136 |
| Outcome-window checks passed | 136 |
| Missing product counts | 136 |
| Retail adoption scores populated | 0 |

## Label assessment

All source rows represent observed retail presence within the declared January 1–July 31, 2025 window. Under the current interim rule, linked rows may carry:

```text
retail_adoption_label = 1
retail_label_status = provisional_positive_presence
```

This is evidence of catalog presence, not unit sales, demand, or confirmed non-adoption. No negative labels are created by this stage.

## Findings

- The retail source is aligned to the NBS reference through the validated mapping status.
- The retail source uses `SS` while the feature run uses `Spring`; this is a compatible seasonal normalization for the current handoff and should remain documented.
- 40 rows link to the selected 80-row feature run; 96 valid retail outcomes remain unlinked because their colors are not present in that feature run.
- Product counts are missing for all 136 source rows, so product-level adoption intensity cannot be calculated.
- No continuous retail adoption score is available.
- The current source cannot support a reliable negative label without an approved coverage rule.

## Decision

The 40 linked retail outcomes remain eligible for the controlled outcome-validation dataset as provisional positive-presence labels. The 96 unlinked outcomes remain audit-only and must not be forced into the selected feature run.

## Boundary confirmation

- No database writes were performed.
- No retail labels were added to `engineered_features`.
- No negative labels were created.
- No model training occurred.

Next stage: Stage 3 — approve the negative-label policy.
