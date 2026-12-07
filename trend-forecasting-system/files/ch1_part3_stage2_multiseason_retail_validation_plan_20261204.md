# Chapter 1 — Part 3 — Stage 2 Output

## SS2025 Multi-Season Retail Validation Plan

**Execution Structure:** Chapter 1 — SS2025 Retail Adoption-Presence Validation  
**Part:** Part 3 — Retail Adoption Assessment  
**Stage:** Stage 2 — Prepare the multi-season retail validation plan  
**Date:** 2026-12-04  
**Status:** COMPLETE — future validation plan documented  
**Database writes:** None  
**Model training:** None

## 1. Purpose

Define the next validation design after the SS2025 exploratory runway-to-retail adoption analysis. The purpose is to test whether pre-season runway, social, and Google Trends signals generalize across seasons.

## 2. Current SS2025 baseline

| Item | Current state |
|---|---|
| Vogue feature colors | 80 |
| Retail-present colors | 40 |
| Retail-absent colors | 40 |
| Feature window | 2024-08-01 through 2024-11-30 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Retail outcome meaning | Assortment presence/absence |
| Google Trends coverage | Sparse |
| Time-based holdout | Not available |

## 3. Multi-season design

The recommended future design is:

```text
Earlier season(s) → training data
Later season      → time-based holdout
```

For each season, the workflow must preserve:

- runway show and feature cutoff dates;
- social observation window;
- Google Trends observation window;
- retail outcome window;
- editorial outcome window, if used;
- NBS reference version;
- mapping version; and
- feature run ID.

## 4. Required future data

Before adding a season to supervised training or holdout evaluation, confirm:

1. Vogue runway colors are mapped to the 267-color NBS reference;
2. social extraction and aggregation cover the defined pre-forecast window;
3. Google Trends data is aligned to the same pre-forecast schedule;
4. retail sources and observation dates are documented;
5. retail adoption labels use the same presence definition;
6. editorial labels use a documented article-coverage rule;
7. feature and outcome windows do not overlap improperly; and
8. each season has a unique run ID and reproducible source lineage.

## 5. SS2024 status

SS2024 editorial processing is currently paused because most editorial terms do not have unique NBS mappings. It should not be used as a supervised editorial holdout until the mapping and coverage issues are resolved.

SS2024 may be reconsidered later if:

- ambiguous terms receive approved single NBS mappings;
- the article coverage set is finalized;
- retail outcomes are aligned to the same season; and
- the pre-forecast feature window is documented.

## 6. Model evaluation plan

When multiple seasons are available:

- train on earlier seasons;
- hold out the latest season;
- evaluate editorial and retail targets separately;
- compare against the proxy baseline;
- report F1, ROC-AUC, precision, recall, and confusion matrices where valid;
- report class balance and source coverage by season; and
- avoid mixing post-forecast outcomes into pre-forecast features.

## 7. Google Trends improvement plan

The current SS2025 Google Trends coverage is too sparse for strong conclusions. Future packages should aim to:

- cover more of the Vogue/NBS feature population;
- preserve missingness flags separately from true zero values;
- retain query and mapping lineage; and
- validate that the Trends window ends before the forecast cutoff.

No historical SS2025 feature values are changed by this plan.

## 8. Stage decision

Chapter 1 Part 3 is complete for the current SS2025 cycle. The SS2025 result is an exploratory signal-to-retail adoption assessment, not a multi-season generalization test.

The next chapter may begin with its own Part-local Stage 0 when the project is ready to revise the editorial ground-truth workflow.

## 9. Boundary confirmation

- No database rows were inserted or updated.
- `engineered_features` was not modified.
- No model was retrained.
- SS2024 editorial files remain paused.
- No new season was added to the training data.

## 10. Traceability

- Part 3 Stage 0: `files/ch1_part3_stage0_ss2025_signal_adoption_comparison_20261204.md`
- Part 3 Stage 1: `files/ch1_part3_stage1_ss2025_signal_coverage_limitations_20261204.md`
- SS2024 pause record: `docs/SS2024_EDITORIAL_PAUSE_RECORD_20261204.md`
- SS2025 feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`

### Revision notation — 2026-12-04

Chapter 1 concludes with a documented multi-season validation plan. The current SS2025 output remains an exploratory adoption-presence assessment; future seasons are required for time-based generalization testing.
