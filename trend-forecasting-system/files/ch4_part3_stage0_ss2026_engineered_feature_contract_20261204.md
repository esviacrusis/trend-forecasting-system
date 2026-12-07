# Chapter 4 → Part 3 → Stage 0 — SS2026 engineered-feature contract

Execution date: 2026-12-04 (America/Los_Angeles)  
Status: **PASS**  
Execution type: read-only code and database contract audit

## Approved contract

- Feature grain: `(color_id, season, year, feature_window_start, feature_window_end, run_id)`.
- Season/year source of truth: `shows` joined to `runway_color_presence`.
- SS2026 database season/year: `Spring`, `2026`.
- Feature window: `2025-08-01` through `2025-11-30`.
- X sources: Vogue/runway, `platform_color_signal`, and `trends_signal`.
- Editorial and retail: excluded from same-forecast X; editorial remains post-cutoff Y; retail is deferred.

## Source readiness

- SS2026 Vogue shows: 19
- SS2026 Vogue runway_color_presence rows: 4,052
- SS2026 platform_color_signal rows under run e40c7330-fc0e-49f2-b366-319082d9c905: 22,151
- SS2026 trends_signal rows under run e3596488-85d0-410c-9597-7803ad316514: 13
- Existing Spring 2026 engineered_features rows: 0

## Findings

No contract failures found.

## Next action

Stage 0 is complete. Proceed to Chapter 4 → Part 3 → Stage 1 for the controlled SS2026 feature-build execution.
