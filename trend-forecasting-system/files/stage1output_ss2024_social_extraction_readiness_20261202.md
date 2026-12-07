# Stage 1 SS2024 Social-Extraction Readiness

**Execution date:** 2026-12-02  
**Status:** Complete; readiness output only  
**Extraction run:** `92f3694f-0159-462c-926f-088bd2e65a23`

## Source profile

| Measure | Rows |
|---|---:|
| Frozen source posts | 16885 |
| Ready for text and/or image extraction | 16885 |
| Text-only posts | 11971 |
| Media-only posts | 0 |
| Text and media posts | 4914 |
| Neither text nor media | 0 |
| Reply posts | 350 |

## Extraction paths

```text
text_and_image: 4914
text: 11971
image: 0
audit_only: 0
```

## Language distribution

```text
{'en': 16885}
```

## Post-type distribution

```text
{'original': 16885}
```

## Decision

All frozen posts have text, media, or both and are eligible for an extraction path. No posts are currently audit-only because of missing text and media. Text and image evidence must remain separately traceable in later stages.

The output does not extract colors and does not write to `social_post_extractions`.

Next stage: Stage 2 — text color-term extraction.
