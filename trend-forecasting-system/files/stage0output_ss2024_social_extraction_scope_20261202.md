# Stage 0 SS2024 Social-Extraction Scope Freeze

**Execution date:** 2026-12-02  
**Status:** Complete; source manifest frozen

## Frozen scope

| Item | Result |
|---|---|
| Season/year | Spring 2024 |
| Source table | `social_posts` |
| Target table | `social_post_extractions` |
| Source window | 2023-08-01 through 2023-11-30 inclusive |
| Source rows frozen | 16885 |
| Duplicate post IDs | 0 |
| New extraction run ID | `92f3694f-0159-462c-926f-088bd2e65a23` |
| Prior Stage 0 runs before this run | 0 |
| Canonical standard | ISCC-NBS |

## Source readiness counts

| Measure | Rows |
|---|---:|
| Posts with text | 16885 |
| Posts with media | 4914 |
| Posts with neither text nor media | 0 |

Platform counts:

```text
{"1": 16885}
```

## Run boundary

The run record was created and closed for source-scope tracking only. No rows were inserted into `social_post_extractions`.

The frozen manifest is the only authorized Stage 1 input. Subsequent stages must use `extraction_run_id = 92f3694f-0159-462c-926f-088bd2e65a23` for lineage.

## Output

`stage0output_ss2024_social_extraction_source_manifest_20261202.csv`

Next stage: Stage 1 — source-text and media readiness.
