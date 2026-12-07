# Stage 6 SS2024 Social-Extraction Ingestion

**Execution date:** 2026-12-02  
**Status:** Complete; controlled ingestion successful  
**Extraction run:** `92f3694f-0159-462c-926f-088bd2e65a23`

## Ingestion results

| Check | Result |
|---|---:|
| Staged rows validated | 5811 |
| Duplicate staged post IDs | 0 |
| Staged run ID matches target run | Pass |
| Source `social_posts` foreign-key matches | 5811 |
| Prior rows for this run before ingestion | 0 |
| Rows inserted/upserted | 5811 |
| Target rows after ingestion | 5811 |

## Target boundary

Rows were loaded into `social_post_extractions` using the existing table schema. The ingestion preserved text/image evidence, NBS arrays, mapping statuses, confidence arrays, reference versions, and the dedicated run ID.

The 11,074 source posts without staged color observations were not inserted as extraction rows and were not treated as negative color signals.

## Database effect

- `social_post_extractions`: 5,811 rows loaded for this SS2024 extraction run.
- `social_posts`: unchanged.
- `engineered_features`: unchanged.
- Existing SS2025 extraction runs: unchanged.
- The run record was updated with Stage 6 ingestion counts.

## Limitations retained

- Sentiment and fashion-context scores remain null for these rows.
- 255 media download failures remain represented in the staged audit, not as successful image colors.
- Ambiguous NBS mappings remain flagged and were not force-resolved.
- Full-image colors may include background colors because garment segmentation was not applied.

SS2024 social extraction ingestion is complete. The next downstream activity is post-ingestion validation and, only after approval, rebuilding SS2024 platform signals/features.
