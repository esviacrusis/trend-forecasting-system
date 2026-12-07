# Stage 5 Supervised-Target Decision

**Decision date:** 2026-12-02  
**Status:** Target selected; training remains gated

## Decision

The first supervised target candidate will be:

```text
retail_adoption_label
```

Editorial ground truth remains a separate validation target:

```text
editorial_label
```

No combined editorial/retail target is approved.

## Rationale

Retail is selected as the first target candidate because it has broader current coverage:

| Target | Labeled rows | Current condition |
|---|---:|---|
| `retail_adoption_label` | 40 | Provisional positive presence only |
| `editorial_label` | 5 | Confirmed positive evidence only |

Retail provides a larger initial research sample, while editorial remains valuable as an independent validation source. This selection does not mean that retail is a complete commercial-demand target.

## Training gate

The supervised model must **not be trained yet** as a binary classifier because:

- all 40 retail labels are positive;
- no approved retail negative labels exist;
- the current data cannot estimate class separation;
- product counts and continuous adoption scores are incomplete; and
- a positive-only target would not support reliable precision, specificity, or false-positive analysis.

The target is selected for implementation planning, not authorized for immediate model execution.

## Required training dataset behavior

When training is authorized, the model must:

1. use `retail_adoption_label` explicitly as `Y`;
2. use only pre-forecast `engineered_features` columns as `X`;
3. exclude rows with a null retail label;
4. exclude `editorial_label` and all other outcome columns from predictors;
5. preserve the feature run ID and outcome policy version;
6. use a time-aware validation design when multiple seasons exist; and
7. retain the proxy artifact as the baseline comparison.

## Editorial evaluation role

Editorial labels will not be merged into the retail target. They will be used separately to assess whether retail-positive predictions also have supporting editorial evidence. The current editorial sample is too small to serve as the first standalone training target.

## Decision outcome

```text
First target candidate: retail_adoption_label
Editorial role: separate validation target
Combined target: deferred
Training execution: not yet authorized
```

Next stage: Stage 6 — implement the outcome-based training mode without changing the existing proxy path.
