# Chapter 7 → Part 1 → Stage 2 — Signal coverage and drift

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH COVERAGE FINDINGS**  
Execution type: read-only feature-run coverage comparison

## Feature-run coverage table

| Season/year | Run ID | Rows | Twitter/X | Instagram | Google Trends | Editorial fields | Velocity/persistence |
|---|---|---:|---:|---:|---:|---:|---:|
| SS2025 | `b865d32c-3b08-475b-be8c-d12a4bb5aa12` | 80 | 0/80 | 0/80 | 0/80 | 0/80 | 0/80 |
| SS2025 | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` | 80 | 80/80 | 80/80 | 3/80 | 0/80 | 80/80 |
| SS2025 | `e4ce9e4c-613b-49a3-a670-651a56718de8` | 80 | 80/80 | 80/80 | 0/80 | 0/80 | 80/80 |
| SS2025 | NULL run ID baseline | 80 | 0/80 | 0/80 | 0/80 | 0/80 | 0/80 |
| SS2026 | `83204b96-7128-4dc4-9c58-89a923f6488e` | 236 | 236/236 | 234/236 | 12/236 | 0/236 | 236/236 |

## Drift findings

- SS2026 has broader runway color coverage: 236 rows versus 80 rows in each comparable SS2025 run.
- Twitter/X coverage is complete in the controlled SS2025 social run and SS2026 run.
- Instagram coverage is nearly complete in SS2026 at 234/236 rows.
- Google Trends is sparse in both seasons: 3/80 in the strongest SS2025 run and 12/236 in SS2026.
- Editorial fields remain NULL in engineered features for both seasons by design because editorial is a post-forecast target.
- The NULL-run-ID SS2025 baseline is retained historically but should not be used for lineage-sensitive comparison.

## Decision

The main cross-season coverage risk is Google Trends sparsity, not absence of runway or social features. Feature coverage differs by run, so future comparisons must use explicit run IDs and must not combine the historical NULL-run baseline with controlled runs.

These are coverage findings, not evidence of model performance drift.

## Next action

Proceed to Chapter 7 → Part 1 → Stage 3 to identify unstable colors, sources, or features and record stability findings.
