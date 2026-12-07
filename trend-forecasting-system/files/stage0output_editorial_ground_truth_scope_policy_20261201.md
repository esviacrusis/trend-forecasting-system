# Editorial Ground Truth Stage 0 Output — Scope and Policy Freeze

**Stage:** 0 — Scope, policy, and run freeze  
**Execution date:** 2026-12-01  
**Status:** COMPLETE  
**Database writes:** None

## 1. Selected reference file

The selected editorial reference is the latest revised validation workbook:

```text
/Users/eric/Downloads/Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx
```

The file exists and is the most recently modified of the three reviewed editorial reference workbooks.

Earlier reference files remain historical context only:

```text
Additional Color Validation for SS2025_file generated Nov 30, 2026.xlsx
Editorial_Trending_Colors_2023_2025_REVISED.xlsx
```

## 2. Frozen analytical scope

| Item | Approved value |
|---|---|
| Forecast season | Spring 2025 |
| Editorial outcome window | 2025-01-01 through 2025-07-31 |
| Feature/input window | 2024-08-01 through 2024-11-30 |
| Canonical color standard | ISCC-NBS / NBS-aligned `color_canonical` |
| Accepted mapping basis | Supplied revised NBS mappings |
| Target feature run | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Destination table | `public.editorial_ground_truth` |

## 3. Frozen label policy

The first editorial ingestion will contain confirmed positive labels only:

```text
confirmed editorial evidence → editorial_label = 1
insufficient evidence → staging review only
unmatched evidence → staging review only
no confirmed evidence → not automatically editorial_label = 0
```

The negative-label coverage rule remains deferred. No negative labels will be created during the initial editorial ingestion.

## 4. Feature linkage policy

Confirmed editorial positives will be linked to the selected engineered-feature run using:

```text
color_id
season = Spring
year = 2025
run_id = bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

Only candidates with one valid `feature_id` will proceed to the final load file. Candidates without a matching feature row will remain in an audit output.

## 5. Stage 0 decisions

- The latest revised validation workbook is the authoritative staging reference.
- The supplied 36 NBS mappings are the starting accepted mappings for validation.
- Article-level evidence will be preserved before aggregation.
- `editorial_ground_truth` will receive one final row per linked `feature_id`.
- Editorial outcomes will not be added to `engineered_features`.
- No database changes were made in Stage 0.

## 6. Stage 0 exit criteria

Stage 0 is complete because:

- the source file is identified;
- the Spring 2025 scope is frozen;
- the editorial outcome window is frozen;
- the target engineered-feature run is identified;
- the NBS mapping basis is specified;
- the positive-only label policy is approved for the initial ingestion;
- no database writes occurred.

## 7. Next stage

Proceed to **Stage 1 — Source profile and NBS validation**.

Stage 1 will inspect the selected workbook, count the article/color evidence, verify the supplied NBS mappings against `color_canonical`, and isolate unresolved or insufficient records.

## 8. Traceability

- Final process specification: `docs/EDITORIAL_GROUND_TRUTH_FINAL_STAGING_AND_INGESTION_20261201.md`
- Outcome-label specification: `docs/OUTCOME_LABELS_PROXY_EDITORIAL_RETAIL_SPEC_20261201.md`
- Target engineered-feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Final destination: `public.editorial_ground_truth`

### Revision notation — 2026-12-01 22:45 PST

Stage 0 froze the latest revised editorial reference, SS2025 outcome window, NBS-only mapping basis, selected feature run, and confirmed-positive-only ingestion policy. No data was changed.
