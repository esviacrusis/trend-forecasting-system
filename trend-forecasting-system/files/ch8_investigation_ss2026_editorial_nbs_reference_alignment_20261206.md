# Chapter 8 Investigation — SS2026 Editorial NBS Reference Alignment

**Investigation date:** 2026-12-06 (America/Los_Angeles)  
**Status:** COMPLETE — NBS identity aligns; numeric project IDs do not  
**Database writes:** None

## 1. Files and fields compared

Source workbook:

```text
/Users/eric/Downloads/editorial_ground_truth_ingest_till_2026_pantone_nbs_mapped.xlsx
```

Worksheet:

```text
Mapped Editorial Colors
```

Authoritative source fields used:

- `nbs_number`
- `nbs_name`

Database fields used:

- `colors.iscc_nbs_number`
- `colors.iscc_nbs_level3`
- `colors.iscc_nbs_level2`
- `colors.iscc_nbs_level1`
- `colors.color_id`
- `colors.color_name`

## 2. NBS alignment results

| Check | Result |
|---|---:|
| SS2026 source rows | 183 |
| Unique source NBS numbers present | 73 |
| Rows with NBS number | 142 |
| Rows with blank NBS number | 41 |
| Rows with NBS name | 183 |
| NBS-number matches to database | 142 |
| Exact NBS Level 3 name matches | 183 |
| Unique name-only matches for blank-number rows | 41 |
| Unresolved NBS names | 0 |

All 183 SS2026 editorial rows have an NBS name that uniquely matches a database `colors.iscc_nbs_level3` value. The 41 rows with blank `nbs_number` can have their NBS number recovered from that unique canonical NBS Level 3 name.

## 3. Numeric `color_id` finding

The workbook’s numeric `color_id` is not the database canonical `colors.color_id`.

Example:

```text
Workbook color_id 1 = Black
Database color_id 1  = Vivid pink
```

This explains the earlier validation problem. Matching on the workbook’s numeric `color_id` associated editorial labels with the wrong database color identity.

The correct remapping direction is:

```text
editorial nbs_number / nbs_name
        → colors.iscc_nbs_number / iscc_nbs_level3
        → database colors.color_id
        → SS2026 engineered_features and model_predictions
```

## 4. Hierarchy-field note

The workbook’s `iscc_level1`, `iscc_level2`, and `iscc_level3` fields do not consistently match the database hierarchy fields for all rows. The canonical comparison therefore uses `nbs_number` and `nbs_name` first. The database `colors.iscc_nbs_level1`, `iscc_nbs_level2`, and `iscc_nbs_level3` remain the authoritative hierarchy after the canonical database `color_id` is resolved.

## 5. Investigation conclusion

The NBS reference itself is usable and aligned with the database’s 267-color NBS standard. The problem was the workbook’s legacy/project numeric `color_id`, not the NBS color standard.

The earlier 159-row fallback validation dataset is invalid for model evaluation because it used the misaligned numeric `color_id`. It must be rebuilt using the NBS-based remapping.

## 6. Required corrective action

Before resuming Chapter 8:

1. Resolve each SS2026 editorial row to database canonical `color_id` using NBS identity.
2. Fill the 41 missing source NBS numbers from their unique NBS names.
3. Match the canonical database `color_id` to SS2026 engineered features and predictions.
4. Recalculate linkage coverage and retain unmatched rows for audit.
5. Rebuild the metric-eligible file.
6. Recalculate confusion matrices and ranking metrics only after the corrected linkage passes validation.

No database changes were made by this investigation.
