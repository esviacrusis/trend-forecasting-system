# Editorial Ground Truth Stage 1 Output — Source Profile and NBS Validation

**Stage:** 1 — Source profile and NBS validation  
**Execution date:** 2026-12-01  
**Status:** COMPLETE WITH REVIEW ITEMS  
**Database writes:** None

## 1. Source reviewed

```text
Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx
```

Workbook characteristics:

- one worksheet: `Sheet2`;
- 36 populated data rows;
- 36 distinct editorial color terms;
- 29 distinct NBS IDs;
- all rows include an article URL;
- all rows include a Pantone equivalent and an NBS description;
- 8 rows have an unverified publication date.

## 2. NBS validation

All 29 distinct NBS IDs were found in the live 267-row `color_canonical` reference.

Result:

```text
36 of 36 rows matched color_canonical through their NBS ID
0 NBS IDs unresolved
```

The workbook’s NBS description was consistent with the corresponding canonical NBS name for the IDs checked. No color lexicon lookup was required for this Stage 1 validation.

## 3. Scope results

The approved SS2025 scope accepts both `Spring 2025` and `Spring/Summer 2025` source labels, normalized to `Spring`.

| Classification | Rows | Meaning |
|---|---:|---|
| Eligible for Stage 2 | 24 | SS2025 season and verified publication date |
| Review required: unverified date | 8 | SS2025 season but publication date is `Unverified` |
| Review required: out-of-scope season | 4 | Source season is `Fall/Winter 2025` |
| Total | 36 | All source rows retained |

The review rows are not discarded. They remain in the scope-review output until Stage 2 policy is applied.

## 4. Mapping-status profile

The workbook contains multiple validation descriptions for the Pantone/NBS relationship, including:

- `Supported`;
- `Supported semantic match`;
- `Strong name match`;
- `Strong exact-name match`;
- `Exact-name candidate`;
- `Inferred`;
- `Broad editorial category`;
- `Metallic system required`; and
- related alias/alternative descriptions.

These descriptions are retained as source evidence. Stage 1 does not reinterpret them or downgrade the supplied NBS ID when the NBS ID is present in `color_canonical`.

## 5. Stage 1 outputs

Full validated profile:

```text
files/stage1output_editorial_ground_truth_nbs_validation_20261201.csv
```

Scope-review output:

```text
files/stage1output_editorial_ground_truth_scope_review_20261201.csv
```

The full profile retains all 36 rows. The review file contains 12 rows:

- 8 rows with unverified publication dates;
- 4 Fall/Winter 2025 rows outside the SS2025 scope.

## 6. Stage 1 decision

**Proceed to Stage 2 with the 24 eligible rows.**

The 12 review rows remain available for audit and may be reconsidered only if the scope or date policy is explicitly changed. No editorial labels have been created, and no database ingestion has occurred.

## 7. Next stage

Stage 2 will normalize the eligible article evidence while preserving source references, normalized season/year, outcome-window metadata, NBS IDs, and source lineage.

## 8. Traceability

- Stage 0: `files/stage0output_editorial_ground_truth_scope_policy_20261201.md`
- Final staging specification: `docs/EDITORIAL_GROUND_TRUTH_FINAL_STAGING_AND_INGESTION_20261201.md`
- Profile script: `scripts/stage1_profile_editorial_ground_truth.py`
- Canonical reference: `public.color_canonical`

### Revision notation — 2026-12-01 23:00 PST

Stage 1 confirmed all 29 distinct NBS IDs against `color_canonical`, retained all source rows, and isolated 12 scope/date review rows. No data was changed in the database.
