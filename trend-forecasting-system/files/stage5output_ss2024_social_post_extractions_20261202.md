# Stage 5 SS2024 Social Extraction Consolidation

**Execution date:** 2026-12-02  
**Status:** Complete; load-ready staged output  
**Extraction run:** `92f3694f-0159-462c-926f-088bd2e65a23`

## Coverage

| Measure | Rows |
|---|---:|
| Frozen source posts | 16885 |
| Posts with text color observations | 1444 |
| Posts with processed image observations | 4659 |
| Posts with any staged observation | 5811 |
| Posts without staged color observation | 11074 |
| Posts with unresolved/ambiguous observations | 5221 |
| Stage 4 observation rows consolidated | 19300 |
| Database rows inserted | 0 |

## Output design

The CSV is one row per post and retains the existing `social_post_extractions` fields plus staging audit fields. Text and image evidence are preserved together through `evidence_types`; unresolved observations are retained in `unresolved_observations_json`.

The `detected_color_ids` field contains selected mapped NBS-backed canonical IDs. Ambiguous candidates and failed image items remain in the unresolved audit field and are not silently treated as mapped.

## Validation status

- Every staged row carries the Stage 0 extraction run ID.
- The output has one row per `post_id`.
- No source post is assigned a negative color signal because it lacks a staged color observation.
- Sentiment and fashion-context fields remain blank because this SS2024 process has not yet recomputed those measures.
- The file is ready for schema validation, but not yet approved for database ingestion.

Next stage: Stage 6 — controlled database ingestion after schema and row-count approval.
