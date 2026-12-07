# Stage 4 Output — UUID-Linked Feature Build Comparison

**Completed:** 2026-12-01 18:28:28 PST  
**UUID-linked run:** `b865d32c-3b08-475b-be8c-d12a4bb5aa12`  
**Baseline:** `engineered_features.run_id IS NULL`  
**Database action:** Read-only comparison; no run closure or feature deletion

## 1. Comparison summary

| Metric | NULL-run baseline | UUID-linked run | Result |
|---|---:|---:|---|
| Feature rows | 80 | 80 | Match |
| Distinct colors | 80 | 80 | Match |
| Editorial-null rows | 80 | 80 | Match |
| Google Trends-null rows | 80 | 80 | Match |
| Social-both-null rows | 80 | 80 | Match |
| `adoption_curve = unknown` | 80 | 80 | Match |
| Matched feature grains | — | 80 | Complete |
| Duplicate grains within UUID run | — | 0 | Pass |

## 2. Feature-value comparison

The comparison joined the two builds on:

```text
color_id
season
year
feature_window_start
feature_window_end
```

Results:

```text
matched feature grains: 80
differing feature rows: 0
```

The feature values are identical between the NULL-run baseline and the UUID-linked run. The meaningful change is execution lineage through `run_id`, not feature calculation.

## 3. Source-coverage interpretation

The identical missingness is expected:

- `platform_color_signal` had zero rows;
- `trends_signal` did not overlap the feature windows;
- editorial fields remain outside the current feature-builder;
- retail fields remain outside the current feature-builder.

The UUID-linked build should therefore be treated as a reproducible runway-only baseline with proper run lineage, not as a complete multi-source feature set.

## 4. Run status

The `runs` record remains open:

```text
run_id:      b865d32c-3b08-475b-be8c-d12a4bb5aa12
finished_at: NULL
```

The run should be marked complete in the next stage only after the user accepts the comparison result and the feature-build artifact is ready for downstream use.

## Stage 4 decision

Stage 4 validation passed. The UUID-linked run is structurally correct, matches the NULL-run baseline exactly, contains no duplicate feature grains, and preserves the prior rows. Proceed to **Stage 5 — close the run and record the feature-build status**.
