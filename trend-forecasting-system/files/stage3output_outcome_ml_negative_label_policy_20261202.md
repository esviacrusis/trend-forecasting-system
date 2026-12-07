# Stage 3 Negative-Label Policy Decision

**Decision date:** 2026-12-02  
**Status:** Interim policy approved; negative labels deferred

## Decision

The system will not create negative outcome labels for the current SS2025 dataset.

The approved interim policy is:

```text
positive_only_for_validation
```

## Rationale

The current evidence contains observed positive outcomes but does not provide sufficient coverage to distinguish confirmed non-adoption from missing or incomplete observation.

Current limitations:

- Editorial coverage contains 5 positive labels and no negatives.
- Retail coverage contains 40 provisional positive-presence labels and no negatives.
- 39 of 80 feature rows have neither outcome.
- Retail product counts are missing for all 136 validated retail source rows.
- Retail adoption scores are not available.
- No approved source-completeness threshold exists for declaring a negative.

Therefore:

```text
no evidence found ≠ confirmed negative
```

## Label rules

| Evidence condition | Label action |
|---|---|
| Confirmed editorial evidence within the outcome window | `editorial_label = 1` |
| Observed validated retail presence within the outcome window | `retail_adoption_label = 1` with provisional status |
| No editorial or retail evidence | Keep `NULL` |
| Unverified date, unresolved mapping, or insufficient coverage | Keep `NULL` and retain for audit |
| Confirmed non-adoption under a future approved completeness rule | May become `0` in a future version |

## Consequences for machine learning

- No supervised binary model should be trained on the current outcome labels as if they were a complete positive/negative target.
- The current proxy remains the baseline model.
- The current outcomes may be used for descriptive validation and positive-case recall analysis.
- Specificity, true-negative rate, and false-positive rate cannot be estimated.
- A combined `validated_high_impact_label` remains deferred.

## Requirements for a future negative-label policy

Before creating `0` labels, the project must define and document:

1. minimum editorial source coverage;
2. minimum retail observation and retailer coverage;
3. an explicit observation-completeness period;
4. treatment of missing products, unavailable retailers, and unmapped colors;
5. a versioned policy name and effective date; and
6. a review showing that negative labels are not simply unobserved cases.

## Boundary confirmation

- No negative labels were inserted or generated.
- No database changes were performed.
- `engineered_features` remains unchanged.
- Editorial and retail labels remain separate.
- No model training occurred.

Next stage: Stage 4 — build the governed Y dataset using approved positive labels and `NULL` for unresolved outcomes.
