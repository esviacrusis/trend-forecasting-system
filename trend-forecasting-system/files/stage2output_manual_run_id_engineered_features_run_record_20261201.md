# Stage 2 Output — Manual Run Record and UUID Wiring

**Completed:** 2026-12-01 09:27:26 PST  
**Database action:** One run record inserted; no engineered-feature rows written  
**Pipeline:** `manual_engineered_features_build`

## 1. Run record

| Field | Value |
|---|---|
| `run_id` | `b865d32c-3b08-475b-be8c-d12a4bb5aa12` |
| `pipeline_name` | `manual_engineered_features_build` |
| `season` | Spring |
| `year` | 2025 |
| `scope` | `run_id_controlled_comparison` |
| `stage` | 2 |
| `status` | Started; `finished_at` remains NULL until the feature build completes |

## 2. Code change

`build_engineered_features.py` was updated so that:

- the command-line entry point requires `--run-id`;
- the supplied value must be a valid UUID;
- execution fails before database work if the UUID is missing or invalid;
- the UUID is passed into the existing feature-row construction and insert logic.

The revised execution form is:

```bash
python3 build_engineered_features.py --run-id b865d32c-3b08-475b-be8c-d12a4bb5aa12
```

## 3. Scope controls

- Existing NULL-run engineered-feature rows were preserved.
- No source tables were modified.
- No engineered-feature rows were inserted in Stage 2.
- Feature calculations were not changed.
- Editorial and retail remain post-forecast SS2025 validation sources.

## 4. Stage 2 exit criteria

| Check | Result |
|---|---|
| Feature-builder entry point revised | Pass |
| UUID format validated | Pass |
| Corresponding `runs` record inserted | Pass |
| Run UUID captured | Pass |
| Existing NULL-run rows preserved | Pass |
| Feature rows inserted | No; deferred to Stage 3 |

## Stage 2 decision

Proceed to **Stage 3 — execute `build_engineered_features.py` with the registered UUID**. The expected output is a new UUID-linked feature build that can be compared with the existing 80-row NULL-run baseline.
