# Chapter 7 → Part 2 → Stage 1 — SS2026 training-inclusion decision

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **DEFERRED — NOT YET ELIGIBLE FOR TRAINING INCLUSION**  
Execution type: read-only training-set governance decision

## SS2026 evidence reviewed

- Feature rows: **236**.
- Persisted editorial predictions: **236**.
- Conflict-free linked editorial evaluation rows: **48**.
- Candidate labels withheld as NULL for unresolved NBS: **41 source rows**.
- Conflicting NBS rollups: **16 canonical colors**.
- Approved NBS colors not present in the feature run: **9**.
- SS2025-to-SS2026 temporal separation: confirmed.

## Decision

Do **not** add the current SS2026 outcome labels to the next training set yet. SS2026 may become eligible for a future training set only after the following conditions are met:

1. Resolve or formally retain the 16 conflicting NBS colors under an approved aggregation policy.
2. Resolve the 41 unresolved-NBS rows or document their permanent NULL exclusion.
3. Reconcile the nine approved NBS colors absent from the feature run.
4. Reconfirm the complete 22-article review universe and negative-label policy.
5. Rebuild a season-level outcome dataset with one row per authoritative NBS/feature color.
6. Recalculate class balance and retain SS2026 as the latest untouched holdout until the retraining design is approved.

## Why inclusion is deferred

Adding the current partial labels would mix approved, conflict-filtered, and unavailable outcomes into a training target. That could teach the next model the staging exclusions rather than the editorial outcome policy and would make the SS2025-to-SS2026 evaluation no longer independent.

## Future training rule

After the conditions above are satisfied, SS2026 may be added to a future training set only if another later season remains untouched as the evaluation holdout. SS2026 should not be used both to evaluate the current model and to train the same reported evaluation result.

## Decision boundary

- Current model artifact remains unchanged.
- SS2026 labels remain evaluation evidence, not training input.
- No retraining occurred.
- No threshold change occurred.
- Retail data remains outside the decision because SS2026 retail outcomes are unavailable.

## Next action

Proceed to Chapter 7 → Part 2 → Stage 2 to define the next temporal holdout season and future training design.
