# Chapter 5 → Part 3 → Stage 1 — SS2026 coverage-aware forecast report

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **PASS WITH COVERAGE LIMITATIONS**  
Execution type: read-only forecast and feature-coverage analysis

Prediction run ID: `674dbba9-0931-49ec-8617-7460703f76e7`  
Feature run ID: `83204b96-7128-4dc4-9c58-89a923f6488e`

## Coverage across scored colors

| Source/field | Populated rows | Coverage |
|---|---:|---:|
| Runway prominence | 236/236 | 100.0% |
| Twitter/X weighted engagement | 236/236 | 100.0% |
| Instagram weighted engagement | 234/236 | 99.2% |
| Google Trends average index | 12/236 | 5.1% |
| Google Trends acceleration | 12/236 | 5.1% |
| Google Trends time to peak | 12/236 | 5.1% |
| Editorial feature fields | 0/236 | 0.0% |
| Cross-platform coverage equal to zero | 0/236 | 0.0% |

## Coverage by probability band

| Probability band | Rows | Instagram populated | Trends populated | Average probability |
|---|---:|---:|---:|---:|
| >= 0.40 | 1 | 1 | 1 | 0.451514 |
| 0.30–<0.40 | 3 | 3 | 2 | 0.349107 |
| 0.20–<0.30 | 22 | 22 | 7 | 0.241627 |
| <0.20 | 210 | 208 | 2 | 0.108488 |

## Highest-ranked colors and source coverage

| Rank | color_id | Color | Probability | Instagram | Trends | Twitter/X | Runway |
|---:|---:|---|---:|---|---|---|---|
| 1 | 263 | White | 0.451514 | yes | yes | yes | yes |
| 2 | 170 | Deep greenish blue | 0.393473 | yes | no | yes | yes |
| 3 | 265 | Medium gray | 0.346734 | yes | yes | yes | yes |
| 4 | 267 | Black | 0.307114 | yes | yes | yes | yes |
| 5 | 107 | Moderate olive | 0.295857 | yes | no | yes | yes |
| 6 | 33 | Brownish pink | 0.295733 | yes | no | yes | yes |
| 7 | 11 | Vivid red | 0.290473 | yes | yes | yes | yes |
| 8 | 97 | Vivid greenish yellow | 0.282682 | yes | yes | yes | yes |
| 9 | 55 | Strong brown | 0.281987 | yes | yes | yes | yes |
| 10 | 4 | Light pink | 0.275545 | yes | yes | yes | yes |

## Findings

- The highest probability band (`>= 0.40`) contains 1 color.
- Of those highest-band colors, 1 has Google Trends coverage and 1 has Instagram coverage.
- Editorial feature fields remain NULL by design because editorial evidence is the post-forecast Y validation source.
- Sparse Trends coverage means the ranking is driven primarily by runway and platform features for most colors.

## Interpretation boundary

This report describes the evidence coverage behind the model ranking. It does not convert missing signals into evidence of low impact, and it does not validate the forecast. Editorial validation remains a Chapter 6 activity.

## Next action

Proceed to Chapter 5 → Part 3 → Stage 2 for the feature-importance explanation.
