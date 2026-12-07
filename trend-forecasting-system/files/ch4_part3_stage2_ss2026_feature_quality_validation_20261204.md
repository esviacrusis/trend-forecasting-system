# Chapter 4 → Part 3 → Stage 2 — SS2026 feature quality validation

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **PASS WITH COVERAGE FINDINGS**  
Execution type: read-only database validation

Validated run ID: `83204b96-7128-4dc4-9c58-89a923f6488e`

## Structural and lineage checks

- Rows: **236**
- Distinct colors: **236**
- Distinct feature IDs: **236**
- Unique approved feature-grain rows: **236**
- Run record exists: **True**
- NULL run IDs: **0**
- Wrong season/year rows: **0**
- Wrong-window rows: **0**
- NULL `features_json` rows: **0**

## NBS/color-canonical coverage

- Feature rows linked to `color_canonical`: **236/236**
- NBS number populated: **236/236**
- NBS Level 1 populated: **236/236**
- NBS Level 2 populated: **236/236**
- NBS Level 3 populated: **236/236**
- NBS mapping status populated: **236/236**

## Null and zero-fill profile

| Field | NULL rows | Zero rows where applicable |
|---|---:|---:|
| runway_looks_with_color | 0 | 0 |
| runway_prominence_score | 0 | 0 |
| twitter_weighted_engagement | 0 | 0 |
| instagram_weighted_engagement | 2 | 0 |
| google_trends_avg_index | 224 | 1 |
| cross_platform_coverage | 0 | 0 |
| avg_velocity_score | 0 | n/a |
| avg_persistence_score | 0 | n/a |
| adoption_curve = unknown | 161 | n/a |

## Findings

- No structural, lineage, scope, or NBS-coverage blockers found.
- Coverage finding: Instagram weighted engagement is NULL for 2 rows.
- Coverage finding: Google Trends average index is NULL for 224 rows; Trends coverage is sparse.
- Coverage finding: Google Trends average index is zero for 1 rows; distinguish zeros from NULLs in downstream analysis.
- Coverage finding: Adoption curve is 'unknown' for 161 rows under the current classification rule.

## Decision

The SS2026 feature run passes structural and NBS validation. Sparse Google Trends coverage, two missing Instagram values, and unknown adoption curves are recorded limitations for scoring and interpretation, not ingestion blockers.

## Next action

Proceed to Chapter 4 → Part 3 → Stage 3 for scoring authorization.
