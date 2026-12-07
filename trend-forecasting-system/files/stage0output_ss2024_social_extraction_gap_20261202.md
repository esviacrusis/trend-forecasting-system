# SS2024 Social-Extraction Gap Diagnostic

**Diagnostic date:** 2026-12-02  
**Status:** Confirmed; no database changes

## Finding

The database contains social color extractions for the SS2025 pre-forecast window, but not for SS2024.

| Window | Social posts | Linked social extractions | Extraction coverage |
|---|---:|---:|---:|
| SS2024 pre-forecast: 2023-08-01 to 2023-11-30 | 16,885 | 0 | 0.0% |
| SS2025 pre-forecast: 2024-08-01 to 2024-11-30 | 23,747 | 9,366 | 39.4% |

## Extraction table profile

- Total `social_post_extractions` rows: 19,276.
- Extraction date range: November 23, 2026 only.
- Extraction runs: 2.
- Platform 1 extractions: 14,583.
- Platform 2 extractions: 4,693.
- Earliest post date represented by an extraction: August 1, 2024.
- Latest post date represented by an extraction: November 30, 2025.

The earliest extraction-linked post is in August 2024, which explains why the 2023 SS2024 post window has no color-extraction records.

## Interpretation

The SS2024 social source posts were ingested, but the color-extraction stage was not run for that historical window. This is a processing-coverage gap, not evidence that SS2024 posts lacked colors.

The SS2025 comparison is valid at the source-coverage level: its August–November 2024 window has extraction records. However, only 9,366 of 23,747 posts have linked extractions, so SS2025 extraction coverage is partial rather than complete.

## Impact

- SS2024 social features cannot currently be built from `social_post_extractions`.
- SS2024 runway and Google Trends can be staged independently.
- SS2024 cannot be treated as a fully aligned five-domain ML package until its social extraction gap is resolved or formally excluded.
- No database update was performed.

## Recommended next action

Run a dedicated SS2024 social-extraction staging process:

1. identify the 16,885 SS2024-window posts;
2. apply the same NBS extraction and mapping methodology used for SS2025;
3. create a new extraction run ID;
4. validate post-to-extraction coverage and NBS mapping status; and
5. only then produce SS2024 social features.

Until that process is completed, SS2024 social coverage should remain marked `missing_extraction` rather than being treated as zero social signal.
