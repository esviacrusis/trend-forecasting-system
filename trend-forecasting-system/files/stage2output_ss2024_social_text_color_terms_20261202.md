# Stage 2 SS2024 Social Text Color-Term Extraction

**Execution date:** 2026-12-02  
**Status:** Complete; text-extraction output only  
**Extraction run:** `92f3694f-0159-462c-926f-088bd2e65a23`

## Method

Text was normalized for case, accents, punctuation, and whitespace. Terms were matched against active NBS canonical names, NBS hierarchy names, and stored canonical synonyms from `color_canonical`. The NBS vocabulary is used only for extraction and candidate identification; image extraction and final social-table ingestion are later stages.

## Results

| Measure | Result |
|---|---:|
| Source posts reviewed | 16885 |
| Posts with at least one NBS-vocabulary term | 1444 |
| Posts without an extracted NBS-vocabulary term | 15441 |
| Text term occurrences | 1711 |
| Unique normalized terms | 19 |
| Single NBS candidate occurrences | 873 |
| Ambiguous NBS candidate occurrences | 838 |
| Active canonical rows used | 267 |

## Most frequent normalized terms

```text
[["black", 615], ["red", 414], ["white", 242], ["blue", 100], ["pink", 83], ["gray", 66], ["brown", 56], ["green", 53], ["yellow", 26], ["purple", 15], ["orange", 14], ["pale blue", 6], ["olive", 5], ["violet", 4], ["deep blue", 3], ["light gray", 3], ["light green", 2], ["dark brown", 2], ["olive green", 2]]
```

## Interpretation

- A post without a matched NBS vocabulary term is not a negative color signal.
- Terms with multiple NBS candidates remain `ambiguous_nbs_candidate`.
- Source terms and candidate NBS IDs are preserved for later mapping review.
- No image colors were extracted in this stage.
- No rows were inserted into `social_post_extractions`.

Next stage: Stage 3 — image-color extraction.
