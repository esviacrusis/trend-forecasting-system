# Outcome Validation Integration Stage 1 Output — Editorial Ingestion

**Stage:** 1 — Controlled editorial ingestion  
**Execution date:** 2026-12-02  
**Status:** COMPLETE / PASSED  
**Editorial ingestion run ID:** `c3700e37-8a6d-4d8a-a4a5-180df024dfcb`  
**Database writes:** Completed successfully

## 1. Input

```text
files/stage5output_editorial_ground_truth_load_20261201.csv
```

The input contained the 5 confirmed-positive editorial rows linked to engineered-feature run:

```text
bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7
```

## 2. Ingestion results

| Check | Result |
|---|---:|
| Rows inserted/upserted | 5 |
| Distinct feature IDs | 5 |
| Positive labels | 5 |
| Negative labels | 0 |
| Invalid feature IDs | 0 |
| Duplicate feature IDs | 0 |
| Destination rows after ingestion | 5 |
| Run status | Passed and closed |

## 3. Ingested editorial positives

| NBS ID | Canonical color | Season/year |
|---:|---|---|
| 7 | Pale pink | Spring 2025 |
| 60 | Light grayish brown | Spring 2025 |
| 181 | Light blue | Spring 2025 |
| 263 | White | Spring 2025 |
| 265 | Medium gray | Spring 2025 |

## 4. Label policy applied

All inserted rows use:

```text
editorial_label = 1
label_method = confirmed_editorial_positive_nbs_validated_ss2025
```

No negative labels were created. Unlinked candidates, unverified-date records, and out-of-scope season records remain in the prior audit outputs.

## 5. Database validation

The final validation confirmed:

- every inserted `feature_id` exists in `engineered_features`;
- every inserted feature belongs to run `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`;
- all rows are Spring 2025;
- all labels are positive;
- no duplicate feature IDs exist; and
- the ingestion run is registered and closed with `publication_status = passed`.

## 6. Stage 1 decision

**Editorial ground truth Stage 1 ingestion is complete.**

Proceed to **Integration Stage 2 — freeze the retail outcome input**.

The retail outcome dataset remains separate from `engineered_features` and will be joined later in the outcome-validation layer.

## 7. Traceability

- Integration Stage 0: `files/stage0output_outcome_validation_integration_scope_20261202.md`
- Editorial load input: `files/stage5output_editorial_ground_truth_load_20261201.csv`
- Editorial staging specification: `docs/EDITORIAL_GROUND_TRUTH_FINAL_STAGING_AND_INGESTION_20261201.md`
- Target feature run: `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7`
- Destination: `public.editorial_ground_truth`

### Revision notation — 2026-12-02 03:15 PST

Integration Stage 1 inserted and validated 5 confirmed-positive editorial labels. No negative labels were created and no feature rows were modified.
