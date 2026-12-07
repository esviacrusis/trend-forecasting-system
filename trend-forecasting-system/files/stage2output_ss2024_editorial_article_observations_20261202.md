# Stage 2 SS2024 Editorial Article Observations

**Execution date:** 2026-12-02  
**Status:** Complete; normalized observation output only

## Results

| Measure | Result |
|---|---:|
| Eligible articles processed | 6 |
| Article/color observation rows | 38 |
| Unique normalized color terms | 38 |
| Duplicate observation keys | 0 |
| NBS mappings assigned | 0 |
| Editorial labels assigned | 0 |

## Method

- The source `Trending Colours Named` field was split on commas.
- Original terms were preserved in `raw_color_term`.
- Normalization lowercased terms, removed accents, normalized ampersands, and trimmed whitespace.
- Each observation retains article URL, publication, publication date, source row, and outcome window.
- Qualifiers inside a single term, such as parentheses or slash-separated wording, were preserved.

## Boundary confirmation

- This stage performs no NBS mapping.
- This stage does not infer editorial labels.
- No database changes were made.
- The three Stage 1 review rows remain excluded.

Next stage: Stage 3 — map normalized SS2024 editorial terms to the NBS standard.
