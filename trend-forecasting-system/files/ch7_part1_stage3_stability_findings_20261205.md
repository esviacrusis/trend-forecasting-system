# Chapter 7 → Part 1 → Stage 3 — Feature and color stability findings

Execution date: 2026-12-05 (America/Los_Angeles)  
Status: **PASS WITH STABILITY RISKS**  
Execution type: read-only cross-run rank-stability analysis

## Analysis scope

The analysis compared the controlled SS2025 runs `bcd5e0bb…` and `e4ce9e4c…` with the SS2026 run `83204b96…`. The same 80 NBS colors are present across all three controlled runs, allowing rank-based comparison for that overlap.

## Source stability

- Twitter/X coverage is complete in all controlled runs: SS2025 80/80 and SS2026 236/236.
- Instagram coverage is complete in controlled SS2025 runs and 234/236 in SS2026.
- Google Trends is unstable and sparse: 3/80 in one SS2025 run, 0/80 in the other, and 12/236 in SS2026.
- Editorial fields are NULL in engineered features by design and are not a feature-stability issue.

## Representative rank-instability findings

Rank-range values are the difference between a color’s percentile rank across the compared controlled runs; higher values indicate greater movement.

| Feature | Representative unstable colors | Maximum observed rank range |
|---|---|---:|
| Runway prominence | NBS 76 Light yellowish brown; NBS 59 Dark brown; NBS 57 Light brown | 0.815 |
| Twitter/X engagement | NBS 6 Dark pink; NBS 155 Greenish gray; NBS 261 Light grayish purplish red | 0.929 |
| Instagram engagement | NBS 250 Moderate purplish pink; NBS 184 Very pale blue; NBS 3 Deep pink | 0.706 |
| Persistence | NBS 3 Deep pink; NBS 251 Dark purplish pink; NBS 153 Greenish white | 0.435 |

## Findings

- Social signal values are available, but their relative ranking can change substantially by season and source window.
- Runway prominence is not stable across seasons for some colors, which is expected when the runway color universe changes.
- Google Trends is not stable enough for color-level drift conclusions because coverage is too sparse.
- The 80-color overlap is useful for diagnostics but does not represent the full 236-color SS2026 universe.

## Decision

The main stability risks are source-window sensitivity, changing runway color universes, and sparse Google Trends coverage. No color should be declared intrinsically unstable or stable from this analysis alone. The results should inform monitoring and future multi-season training design, not trigger threshold changes.

## Next action

Proceed to Chapter 7 → Part 2 → Stage 0 for review of class balance and the SS2026 editorial retraining decision.
