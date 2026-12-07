# Chapter 3 — Part 1 — Stage 0 Output

## SS2025 Retail Model Training Authorization

**Execution Structure:** Chapter 3 — SS2025 Outcome-Based Model Training and Comparative Evaluation  
**Part:** Part 1 — Retail Model Training  
**Stage:** Stage 0 — Confirm final retail target and training command  
**Date:** 2026-12-04  
**Status:** COMPLETE — execution authorized  
**Database writes:** None  
**Model training:** Authorized for Stage 1

## Frozen training input

| Item | Value |
|---|---|
| Target | `retail_adoption_label` |
| Training rows | 80 |
| Positive labels | 40 |
| Negative labels | 40 |
| Feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Feature window | 2024-08-01 through 2024-11-30 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| Policy version | `retail_presence_approved_coverage_v2_20261204` |
| Target file | `files/ch1_part2_stage1_ss2025_retail_target_validated_20261204.csv` |

## Approved model boundary

- Use only pre-forecast `FEATURE_COLUMNS` as `X`.
- Use `retail_adoption_label` as `Y`.
- Preserve the editorial model and proxy artifact as separate baselines.
- Do not modify `engineered_features`.
- Do not create a combined editorial/retail target.
- Do not insert predictions into the database in this training stage.

## Decision

Proceed to **Chapter 3 → Part 1 → Stage 1 — Train the retail adoption model**.

### Revision notation — 2026-12-04

The approved 40-positive/40-negative retail target was authorized for research-only training using the frozen SS2025 feature run.
