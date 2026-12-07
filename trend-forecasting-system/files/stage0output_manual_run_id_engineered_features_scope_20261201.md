# Stage 0 Output — Manual Run ID Feature Build Scope

**Completed:** 2026-12-01 09:22:10 PST  
**Scope:** Controlled rerun of `build_engineered_features.py` with a valid manual run UUID  
**Database action:** None; Stage 0 is policy and scope confirmation only

## 1. Scope decision

The next controlled execution will build the same engineered-feature logic currently implemented in `build_engineered_features.py`, but it will attach a valid UUID to `engineered_features.run_id`.

This is a **run-lineage change**, not a feature-definition change.

## 2. Confirmed policies

| Policy | Decision |
|---|---|
| Target experiment | Spring/Summer 2025 feature-build comparison |
| Run purpose | Manual engineered-feature build |
| Run identity | UUID stored in `runs.run_id` |
| Feature target table | `engineered_features` |
| Existing NULL-run rows | Preserve; do not delete or overwrite during first controlled run |
| Feature calculations | Remain unchanged |
| Source tables | Do not modify |
| Editorial/retail role | Post-forecast validation `Y` for SS2025, not same-forecast `X` inputs |
| Missing run UUID | Must fail before feature insertion |
| Database writes in Stage 0 | None |

## 3. Verified database controls

The live schema confirms:

- `runs.run_id` is a required UUID primary key;
- `runs.pipeline_name` and `runs.params_json` are required;
- `engineered_features.run_id` is a nullable UUID;
- `engineered_features.run_id` references `runs.run_id`;
- the engineered-feature unique key is:

```text
(color_id, season, year, feature_window_start, feature_window_end, run_id)
```

- the current feature build contains 80 rows with `run_id IS NULL`.

## 4. Required execution behavior

Before feature rows are inserted:

1. Create one valid record in `runs`.
2. Capture the generated UUID.
3. Pass the UUID to the feature builder.
4. Insert every new feature row with that UUID.

An arbitrary UUID that is not present in `runs` is not acceptable because it can fail the foreign-key constraint.

## 5. Stage 0 exit criteria

| Check | Result |
|---|---|
| Target scope documented | Pass |
| Existing NULL-run baseline protected | Pass |
| Feature calculation change excluded | Pass |
| Source-table changes excluded | Pass |
| `runs` foreign-key requirement documented | Pass |
| UUID creation authorized for next stage | Pass; Stage 1 next |
| Database changes performed | No |

## Stage 0 decision

Proceed to **Stage 1 — inspect the live run schema and source readiness**. Stage 1 remains read-only and must be completed before creating the manual run record.
