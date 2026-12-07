# Chapter 9 → Part 1 → Stage 0 — Multi-Season Model Improvement Scope

**Execution date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — scope confirmed  
**Execution type:** Read-only planning and readiness review  
**Database writes:** None  
**Model retraining:** None

## 1. Purpose

Chapter 9 begins the improvement work identified after Chapter 8. The objective is to determine whether the system has enough aligned, multi-season evidence to support a future supervised training run and true time-based validation.

Chapter 8 remains closed with:

```text
validated_for_descriptive_review
```

Its SS2026 prediction run will not be modified.

## 2. Approved scope

Chapter 9 will review and, only after approval, prepare:

- runway, social, and Google Trends feature coverage by season;
- editorial and retail outcome coverage by season;
- canonical NBS identity and linkage quality;
- class balance and label completeness;
- forecast-window versus outcome-window separation;
- candidate training and time-based holdout seasons; and
- the evidence required for threshold and model review.

## 3. Required source boundaries

| Source | Role | Boundary |
|---|---|---|
| Vogue runway | Pre-forecast feature signal | Must precede the forecast cutoff |
| Instagram/social posts | Pre-forecast feature signal | Must fall within the approved feature window |
| Google Trends | Pre-forecast amplification signal | Must be aligned to the same feature window |
| Editorial ground truth | Post-forecast outcome | Must remain outside the feature vector |
| Retail adoption | Separate outcome/validation evidence | Must remain outside the feature vector unless a later target design approves otherwise |

## 4. Stage 0 readiness questions

The following questions must be answered in later Chapter 9 stages:

1. Which seasons contain complete or sufficiently complete X-side signals?
2. Which seasons contain approved editorial labels with both positive and negative coverage?
3. Which seasons contain retail adoption evidence, and at what grain?
4. Can each season be linked through canonical NBS identity without relying on invalid numeric-ID assumptions?
5. Which season can be reserved as a true time-based holdout?
6. Are missing observations distinguishable from true zero signal?

## 5. Explicit exclusions at this stage

This stage does not:

- select a new model;
- change the prediction threshold;
- add editorial or retail outcomes to `engineered_features`;
- retrain on SS2026;
- overwrite the frozen SS2026 forecast; or
- declare any new season training-ready.

## 6. Stage decision

Stage 0 is complete. The Chapter 9 workstream is approved to proceed with a read-only inventory of multi-season feature and outcome coverage.

Next:

```text
Chapter 9 → Part 1 → Stage 1 — Multi-season source and outcome inventory
```
