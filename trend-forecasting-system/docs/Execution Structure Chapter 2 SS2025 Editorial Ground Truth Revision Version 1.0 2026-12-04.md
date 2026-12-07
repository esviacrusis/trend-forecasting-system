# EXECUTION STRUCTURE — CHAPTER 2

## SS2025 Editorial Ground Truth Revision

**Version:** 1.0  
**Date:** 2026-12-04  
**Status:** Finalized execution structure

## 1. Purpose

Chapter 2 defines the revised editorial-ground-truth workflow for SS2025. Editorial evidence is maintained as a separate post-forecast outcome and is not inserted into the pre-forecast feature vector.

```text
Vogue + social media + Google Trends
        → engineered_features = X
        → editorial article evidence = Y-editorial
```

## 2. Editorial label policy

```text
editorial_label = 1
```

when a validly mapped runway color appears in at least one article in the complete approved editorial source set during the SS2025 outcome window.

```text
editorial_label = 0
```

when the color is absent from every article in the complete approved editorial source set.

```text
editorial_label = NULL
```

when article coverage is incomplete, the NBS mapping is ambiguous or unresolved, or the evidence is insufficient.

## 3. Parts and stages

### Part 1 — Editorial Source and NBS Validation

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm SS2025 article source and outcome window | Source scope freeze |
| Stage 1 | Profile articles, dates, publications, and NBS mappings | Source and NBS audit |
| Stage 2 | Normalize article/color observations | Article observation file |
| Stage 3 | Resolve or preserve ambiguous NBS mappings | NBS mapping decision file |

### Part 2 — Editorial Coverage and Label Generation

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Confirm the complete approved article universe | Coverage decision |
| Stage 1 | Link article colors to the frozen feature run | Feature linkage file |
| Stage 2 | Generate governed `0/1/NULL` editorial labels | Editorial label file |
| Stage 3 | Validate label timing, NBS linkage, and class balance | Editorial readiness report |

### Part 3 — Editorial Outcome Assessment

| Stage | Activity | Expected output |
|---|---|---|
| Stage 0 | Compare editorial outcomes with runway/social/Trends signals | Editorial validation results |
| Stage 1 | Document mapping, coverage, and sample-size limitations | Limitations record |
| Stage 2 | Prepare multi-season editorial validation plan | Future-season plan |

## 4. Current Chapter 2 status

- SS2025 editorial mappings were validated against the 267-color NBS reference.
- The approved SS2025 article set contains three verified in-window articles.
- The current editorial label file contains 5 positives and 75 coverage-scoped negatives.
- The SS2025 editorial research model was trained separately from the retail target.
- SS2024 editorial processing remains paused and is not part of this SS2025 Chapter 2 execution.

## 5. Boundaries

- Editorial outcomes remain separate from retail adoption outcomes.
- Editorial outcomes are not added to `engineered_features` as same-window predictors.
- Ambiguous NBS mappings do not receive forced canonical labels.
- Absence is treated as `0` only within the approved complete article universe.
- No combined editorial/retail target is created by this Chapter.

## 6. Frozen references

| Reference | Value |
|---|---|
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Feature window | 2024-08-01 through 2024-11-30 |
| Editorial outcome window | 2025-01-01 through 2025-07-31 |
| NBS standard | ISCC-NBS, `NBS-SP-440`, 267 colors |
| Editorial model | `artifacts/trend_model_editorial_ss2025_20261204.joblib` |

## 7. Execution rule

Every finalized Chapter 2 discussion must end with:

```text
Chapter: Chapter 2 — SS2025 Editorial Ground Truth Revision
Part: Part [number and name]
Stage: Stage [number and activity]
Status: [planned / in progress / complete / blocked / paused]
Next action: [next stage requiring confirmation]
```

Stage numbering resets to Stage 0 for every Part.

## 8. Version history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | Finalized Chapter 2 as the SS2025 editorial-ground-truth revision workflow. |
