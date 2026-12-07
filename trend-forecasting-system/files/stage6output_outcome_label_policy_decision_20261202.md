# Stage 6 Outcome-Label Policy Decision

**Decision date:** 2026-12-02  
**Feature run:** `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`  
**Status:** Interim policy finalized; combined target deferred

## Decision

The system will retain editorial and retail outcomes as separate validation labels:

```text
editorial_label
retail_adoption_label
```

No combined `validated_high_impact_label` will be created at this time.

## Approved interim rules

1. Editorial and retail remain post-forecast outcome data (`Y`), outside `engineered_features` (`X`).
2. Missing outcome evidence remains `NULL`; it is not converted to label `0`.
3. Retail `1` remains explicitly provisional presence-based adoption, not sales demand.
4. The current proxy model remains the comparison baseline.
5. Any future combined label must have a versioned policy, negative-label rule, outcome-window lineage, and a new model-training implementation.

## Why a combined target is deferred

Current Stage 4 and Stage 5 evidence is insufficient for a defensible combined target:

- only 5 editorial positives are available;
- 40 retail labels are provisional positives;
- 39 of 80 feature rows have neither outcome;
- only 4 rows have both outcomes;
- all overlapping outcomes are positive;
- no approved negative-label coverage exists; and
- product counts and retail adoption scores are incomplete.

The observed 4-of-4 agreement between editorial and retail is positive-only and cannot establish general agreement or validate an `AND`, `OR`, or weighted-composite policy.

## Training status

| Training mode | Status |
|---|---|
| Proxy baseline from `engineered_features` | Remains available |
| Editorial-only outcome model | Deferred until coverage is sufficient |
| Retail-only outcome model | Deferred until negative coverage and label governance are sufficient |
| Combined outcome model | Deferred; no target created |

No retraining occurred during Stage 6. `build_engineered_features.py` was not rerun because the approved boundary keeps outcome data out of the pre-forecast feature table.

## Required before a final Y target

- approve a defensible negative-label coverage rule;
- expand outcome coverage across the 80-row feature run;
- retain outcome-source and run lineage;
- decide whether editorial and retail are complementary or alternative validators;
- version the final label policy; and
- update the training code to consume the governed target.

## Database and file effects

- No database rows were inserted or updated.
- `engineered_features` was not changed.
- No combined target column was added.
- Stage 3 and Stage 5 outputs remain the controlled validation handoff.

This completes the current outcome-validation integration staging cycle. The proxy remains suitable for baseline comparison, while outcome data is ready for further coverage expansion and policy review.
