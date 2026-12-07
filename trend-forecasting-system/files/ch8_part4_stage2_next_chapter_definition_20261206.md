# Chapter 8 → Part 4 → Stage 2 — Next Chapter Definition

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — next chapter defined  
**Execution type:** Read-only planning and governance record  
**Database writes:** None  
**Model retraining:** None

## 1. Chapter 8 conclusion

Chapter 8 validated the frozen SS2026 forecast against the corrected canonical-NBS editorial outcomes. The result is approved for descriptive post-forecast review only:

```text
validated_for_descriptive_review
```

The evaluation does not support a production-readiness claim, threshold change, or SS2026 retraining decision.

## 2. Recommended next chapter

The next chapter is:

```text
Chapter 9 — Multi-Season Model Improvement and Prospective Validation
```

Its purpose is to improve the evidence base before another supervised training or deployment decision. Chapter 9 should address data coverage, season expansion, feature completeness, and true time-based validation.

## 3. Recommended Chapter 9 structure

### Part 1 — Feature and outcome coverage remediation

Confirm that runway, social, Google Trends, editorial, and—when available—retail evidence are aligned by canonical NBS identity and season. Resolve or formally exclude sparse and conflicting records without fabricating outcomes.

### Part 2 — Multi-season training-set construction

Create a governed training dataset using approved seasons and labels. Keep post-outcome editorial and retail evidence out of each season's pre-forecast feature window. Record label coverage, class balance, and run lineage.

### Part 3 — Model retraining and threshold review

Retrain only after the multi-season dataset passes linkage, leakage, class-balance, and feature-coverage checks. Evaluate candidate thresholds using training-only validation procedures; do not select a threshold from the SS2026 outcome set alone.

### Part 4 — Time-based holdout evaluation

Reserve a later season as a true out-of-time holdout. Report confusion matrices, F1, ROC-AUC, PR-AUC, calibration, Top-K precision, and baseline comparisons. Keep the holdout outcomes separate from model fitting and threshold selection.

## 4. Deferred decisions

The following decisions remain deferred to Chapter 9:

- whether to change the 0.50 threshold;
- whether editorial and retail should be separate targets or a governed composite target;
- whether SS2026 can enter a future training set;
- whether additional seasons are sufficiently complete for supervised training; and
- whether the model meets deployment-readiness requirements.

## 5. What is not required now

Chapter 8 does not require:

- rerunning the corrected NBS linkage;
- changing the frozen SS2026 prediction run;
- updating `engineered_features` with editorial outcomes;
- inserting validation results into the production tables; or
- replacing the Random Forest with the proxy baseline.

## 6. Stage decision

Stage 2 is complete. Chapter 8 is complete with a descriptive-validation status. The recommended next workstream is **Chapter 9 — Multi-Season Model Improvement and Prospective Validation**, beginning with its own **Part 1 → Stage 0** confirmation and scope review.
