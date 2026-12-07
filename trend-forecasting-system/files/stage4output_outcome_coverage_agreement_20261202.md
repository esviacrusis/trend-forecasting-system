# Stage 4 Outcome Coverage and Agreement Review

**Execution date:** 2026-12-02  
**Feature run:** `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`  
**Status:** Complete; review output only

## Purpose

Assess whether the separately maintained editorial and retail outcomes provide sufficient coverage and agreement for the 80-row SS2025 engineered-feature run. This stage does not create a combined target, alter `engineered_features`, or write to the database.

## Coverage summary

| Measure | Result | Rate / interpretation |
|---|---:|---|
| Engineered-feature rows reviewed | 80 | 100% retained |
| Editorial-labeled rows | 5 | 6.25% coverage |
| Retail-labeled rows | 40 | 50.00% coverage |
| Rows with either outcome | 41 | 51.25% coverage |
| Rows with both outcomes | 4 | 5.00% of all features |
| Rows with neither outcome | 39 | 48.75% without outcome coverage |
| Distinct feature colors | 80 | One feature row per color in this run |

## Coverage combinations

| Status | Rows | Editorial label | Retail label |
|---|---:|---:|---:|
| `both` | 4 | 1 | 1 |
| `editorial_only` | 1 | 1 | `NULL` |
| `retail_only` | 36 | `NULL` | 1 |
| `neither` | 39 | `NULL` | `NULL` |

## Agreement review

Agreement can only be evaluated on the four rows where both outcome sources are present. All four have:

```text
editorial_label = 1
retail_adoption_label = 1
```

Observed agreement is therefore **4 of 4 rows (100%)**. However, this is a very small, positive-only overlap. There are no negative labels and no editorial/retail disagreement cases, so the result cannot establish general agreement, label reliability, precision, recall, or a final combined target policy.

## Findings

1. The validation layer correctly preserves all 80 engineered-feature rows.
2. Retail provides broader current coverage than editorial: 40 versus 5 labeled rows.
3. Editorial and retail overlap is limited to 4 rows.
4. The 39 rows with neither outcome must remain unlabeled; they must not be converted to negative labels.
5. The 40 retail labels remain provisional presence labels, not sales or demand labels.
6. Product counts and adoption scores are incomplete, so no defensible continuous retail score is available yet.
7. A combined `high_impact` target is not approved by this review.

## Decision and next-stage recommendation

Coverage is sufficient to perform a preliminary proxy comparison, but insufficient to finalize a supervised-learning target or claim robust editorial-retail agreement. Proceed to Stage 5 using editorial and retail as separate validation targets. Report metrics only for rows with the relevant non-null label, and disclose the small positive-only editorial sample and lack of negative coverage.

## Boundary confirmation

- `engineered_features` remains unchanged.
- Editorial and retail outcomes remain separate.
- No rows were inserted or updated in the database.
- No `validated_high_impact_label` was created.

Next stage: Stage 5 proxy evaluation against the separate editorial and retail outcomes.
