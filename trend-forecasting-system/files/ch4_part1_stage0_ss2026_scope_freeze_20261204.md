# Chapter 4 — Part 1 — Stage 0

## SS2026 Scope and Leakage Freeze

**Execution date:** 2026-12-04  
**Status:** Complete with implementation prerequisite  
**Stage:** Chapter 4 → Part 1 → Stage 0  
**Change type:** Read-only scope and code review; no database or source-data changes

## 1. Scope decision

The SS2026 forecast will use the following temporal separation:

| Item | Approved SS2026 scope |
|---|---|
| Forecast season | Spring/Summer 2026 (`SS2026`) |
| Pre-forecast feature window | 2025-08-01 through 2025-11-30 |
| Forecast cutoff | 2025-11-30, end of day |
| Editorial outcome window | 2026-01-01 through 2026-07-31 |
| Retail outcome | Not available for SS2026; deferred |
| Active outcome path | Editorial validation only |

This follows the established seasonal pattern used for SS2025: August–November pre-forecast inputs followed by January–July post-forecast validation.

## 2. Source-role decision

| Source | SS2026 treatment | Reason |
|---|---|---|
| Vogue/runway | Required `X` source | Defines the SS2026 color universe and runway prominence features. |
| Instagram | Approved pre-forecast `X` source | Use only observations dated on or before 2025-11-30. |
| Google Trends | Approved pre-forecast `X` source | Use only observations dated on or before 2025-11-30. |
| Editorial validation | Active `Y` source | Used after the forecast to evaluate editorial predictions. |
| Retail dataset | Deferred | No SS2026 retail outcome dataset is currently available. |
| Twitter/X | Optional and not required for this run | If absent, record the source as unavailable; do not fabricate values. |

## 3. Leakage-control decision

SS2026 editorial evidence from 2026-01-01 through 2026-07-31 must not be included in the SS2026 `engineered_features` input run. It is reserved for post-forecast `editorial_label` validation.

No SS2026 retail label, retail feature, or combined editorial/retail target will be created in this execution because the retail dataset is unavailable.

## 4. Code review finding

The current `build_engineered_features.py` contains a temporary hardcoded feature-window policy:

```python
feature_window_start = date(2024, 8, 1)
feature_window_end = date(2024, 11, 30)
```

Those dates are correct for the prior SS2025 experiment but are not correct for SS2026. Before Chapter 4 → Part 3 → Stage 1, the feature-window implementation must accept the approved SS2026 window through a controlled parameter or season-aware configuration.

The code also derives season and year from `shows` and `runway_color_presence`; that design remains appropriate and should be preserved.

## 5. Stage 0 acceptance criteria

- [x] SS2026 season and year confirmed.
- [x] SS2026 feature window confirmed as 2025-08-01 through 2025-11-30.
- [x] Forecast cutoff confirmed as 2025-11-30.
- [x] Editorial outcome window confirmed as 2026-01-01 through 2026-07-31.
- [x] SS2026 editorial validation identified as the active outcome path.
- [x] SS2026 retail validation recorded as deferred.
- [x] Leakage policy confirmed.
- [x] Code-level requirement identified: remove or parameterize the SS2025 hardcoded feature window before feature construction.

## 6. Stage 0 decision

Stage 0 is complete. The scope is approved for progression, subject to the feature-window implementation prerequisite.

## 7. Final implementation recommendation

The safest change is a controlled, season-aware parameterization rather than replacing the SS2025 constants. The implementation should:

1. Add explicit `--feature-window-start` and `--feature-window-end` arguments.
2. Add explicit `--season` and `--year` scope arguments so an SS2026 run does not rebuild every season present in `shows` and `runway_color_presence`.
3. Require explicit season/year and window values for new forecast runs.
4. Preserve the existing SS2025 dates only as a clearly labeled legacy compatibility path for controlled reruns.
5. Validate that SS2026 arguments resolve to `SS2026`, `2025-08-01`, and `2025-11-30` before any feature rows are written.
6. Record season, year, feature-window dates, forecast cutoff, source versions, and row counts in `runs.params_json` and the run report.
7. Add a preflight or dry-run mode that reports the expected season, row count, and source coverage before database upsert.
8. Keep the current automatic `run_id` behavior for manual execution and allow an explicit registered `run_id` for controlled reruns.

Simply changing the two hardcoded dates is not recommended because it would leave the script vulnerable to processing multiple seasons under one window and would weaken reproducibility.

The next stage is:

```text
Chapter 4 → Part 1 → Stage 1
Classify pre-cutoff inputs versus post-cutoff outcomes.
```

## 7. Traceability

- Feature builder reviewed: `build_engineered_features.py`
- Prediction script reviewed: `build_model_predictions.py`
- Chapter roadmap: `docs/Execution Structure Chapters 4-7 SS2026 Prediction and Validation Version 1.0 2026-12-04.md`
- NBS reference: ISCC-NBS / NBS-SP-440, 267 colors

## Execution record

```text
Chapter: Chapter 4 — SS2026 Prediction Input Readiness
Part: Part 1 — SS2026 Scope and Leakage Freeze
Stage: Stage 0 — Confirm season, cutoff, feature window, and outcome window
Status: Complete with implementation prerequisite
Next action: Proceed to Stage 1 after confirming temporal classification of available records; implement the finalized season-aware parameterization before feature construction
```
