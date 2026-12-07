# Editorial Ground Truth Stage 5 Output — Final Load Preparation

**Stage:** 5 — Final load preparation  
**Execution date:** 2026-12-01  
**Status:** COMPLETE / READY FOR CONTROLLED INGESTION  
**Database writes:** None

## 1. Input

```text
files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv
```

The input contains the 5 confirmed-positive candidates linked to valid feature IDs in engineered-feature run:

```text
bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

## 2. Load-file results

| Check | Result |
|---|---:|
| Linked input rows | 5 |
| Final load rows | 5 |
| `editorial_label` values | All `1` |
| Distinct feature IDs | 5 |
| Duplicate feature IDs | 0 |
| Missing feature IDs | 0 |
| Negative labels | 0 |
| Database writes | 0 |

## 3. Final destination shape

The output matches the current `editorial_ground_truth` table:

```text
feature_id
editorial_label
label_source
label_method
notes
annotated_at
```

The `notes` field preserves:

- canonical NBS color ID and name;
- article observation count;
- unique article count;
- publication source;
- raw editorial terms;
- outcome window;
- forecast cutoff;
- engineered-feature run ID; and
- source article URLs.

`annotated_at` is intentionally blank in the staging file so the database `now()` default can assign the ingestion timestamp during Stage 6.

## 4. Final load file

```text
files/stage5output_editorial_ground_truth_load_20261201.csv
```

The file is ready for controlled ingestion, subject to the Stage 6 transaction and validation checks.

## 5. Excluded evidence

The following records are not in the load file:

- 16 valid NBS candidates without a matching engineered-feature row;
- 8 rows with unverified publication dates; and
- 4 Fall/Winter 2025 rows outside the SS2025 scope.

They remain in the Stage 1–4 review and audit outputs. They were not converted to negative labels.

## 6. Stage 5 decision

**Proceed to Stage 6 — controlled database ingestion and validation.**

Stage 6 will create an editorial ingestion run, insert the 5 rows, validate foreign keys and uniqueness, confirm all inserted labels are positive, and close the run only after checks pass.

## 7. Traceability

- Stage 4 linkage: `files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv`
- Stage 4 report: `files/stage4output_editorial_ground_truth_feature_linkage_20261201.md`
- Load file: `files/stage5output_editorial_ground_truth_load_20261201.csv`
- Preparation script: `scripts/stage5_prepare_editorial_ground_truth_load.py`
- Final destination: `public.editorial_ground_truth`

### Revision notation — 2026-12-01 23:55 PST

Stage 5 prepared 5 confirmed-positive rows with complete feature linkage and no duplicates. No data was changed in the database.
