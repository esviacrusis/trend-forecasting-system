# Stage 4 SS2024 Social NBS Mapping and Validation

**Execution date:** 2026-12-02  
**Status:** Complete; mapped staging output only  
**Extraction run:** `92f3694f-0159-462c-926f-088bd2e65a23`

## Method

- Text observations use exact matching to the NBS vocabulary and stored canonical synonyms.
- Image observations use nearest active NBS CIELAB centroid.
- Image ambiguity is flagged when the nearest and second-nearest centroid distances differ by less than 2 LAB units.
- Original terms, candidate IDs, LAB distance, mapping confidence, and NBS reference versions are retained.

## Results

| Evidence | Observations | Mapped | Ambiguous | Failed |
|---|---:|---:|---:|---:|
| Text | 1711 | 873 | 838 | 0 |
| Image | 17589 | 6348 | 10986 | 255 |
| **Total** | **19300** | **7221** | **11824** | **255** |

## NBS alignment

- Active canonical rows validated: 267.
- Canonical standard: ISCC-NBS only.
- NBS level 1, level 2, and level 3 are populated for selected mappings.
- Text terms with multiple possible NBS candidates remain `ambiguous` rather than being force-resolved.
- Image mappings retain nearest-centroid LAB distance for later review.

## Limitations

- Image colors were derived from full images without garment segmentation.
- A nearest centroid is an image-color approximation, not a human-confirmed garment-color label.
- Ambiguous and failed observations remain in the staged output for audit.
- No database rows were inserted.

Next stage: Stage 5 — consolidate text and image observations by post and validate extraction coverage.
