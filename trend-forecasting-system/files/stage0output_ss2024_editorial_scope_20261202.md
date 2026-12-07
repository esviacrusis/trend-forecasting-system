# Stage 0 SS2024 Editorial Ground-Truth Scope

**Execution date:** 2026-12-02  
**Status:** Complete; scope gate blocked pending source file

## Scope

| Item | Frozen/provisional value |
|---|---|
| Season | Spring / SS |
| Year | 2024 |
| Provisional outcome window | 2024-01-01 through 2024-07-31 |
| Canonical standard | ISCC-NBS, 267 active canonical rows |
| Target table | `editorial_ground_truth` |
| Required linkage | SS2024 `feature_id` |
| Approved SS2024 article source | Not available |

## Availability checks

- The database contains 5 editorial-ground-truth rows, all from the current SS2025 work.
- No SS2024 engineered-feature run currently exists; the database currently shows only Spring 2025 engineered-feature rows.
- No approved SS2024 editorial article workbook, CSV, or article manifest was found in the project files or Downloads search.
- The existing SS2025 editorial source must not be reused or relabeled as SS2024.

## Stage 0 decision

SS2024 editorial staging is **scope-defined but source-blocked**. The manifest records zero article rows because no approved SS2024 source file is available.

No editorial labels were created and no database changes were made.

## Required prerequisite before Stage 1

Provide or identify the authoritative SS2024 editorial source, including at minimum:

```text
publication
article title or URL
publication date
article color term(s)
source file or article lineage
```

The source must represent the post-forecast SS2024 outcome period. After the source is available, Stage 1 can audit article dates and eligibility.

## Important linkage gate

Even after the article source is provided, final ingestion cannot occur until an SS2024 engineered-feature run creates the required `feature_id` values. Article/NBS staging may proceed before that run, but database ingestion must wait.

Next action: provide/identify the SS2024 editorial source, then begin Stage 1.
