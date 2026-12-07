# Stage 3 SS2024 Social Image-Color Extraction

**Execution date:** 2026-12-02  
**Status:** Complete; raw image-color output only  
**Extraction run:** `92f3694f-0159-462c-926f-088bd2e65a23`

## Method

Available media URLs were downloaded temporarily, converted to RGB, resized for deterministic processing, clustered into up to three dominant colors using MiniBatchKMeans, and converted to CIELAB. Images were not retained after processing. NBS mapping is deferred to Stage 4.

## Results

| Measure | Result |
|---|---:|
| Media items submitted | 6033 |
| Posts with processed image output | 4659 |
| Raw color observations written | 17334 |
| Media items failed | 255 |
| Maximum colors per processed image | 3 |
| NBS mappings assigned in this stage | 0 |
| Database rows inserted | 0 |

## Processing status

```text
{"processed": 17334, "failed:HTTPError": 255}
```

## Interpretation

- The output contains raw RGB and CIELAB observations, not canonical NBS IDs.
- The full image was analyzed; no garment segmentation model was applied.
- Full-image dominant colors may include backgrounds and should be treated as image-level evidence.
- Failed downloads or decodes remain in the output for audit and are not silently dropped.
- Text and image evidence remain separate until the consolidation stage.

Next stage: Stage 4 — NBS mapping and validation.
