# Fashion Color Trend Forecasting Project

This project develops a fashion color-trend intelligence pipeline using runway imagery, Instagram posts, X posts, captions, image analysis, engagement signals, and retail-oriented color standards.

## Project objectives

- Collect fashion imagery and social-media text from Vogue, Instagram, and X.
- Restrict analysis to apparel-related records and images.
- Extract garment colors from images and color terms from captions or posts.
- Standardize image-derived colors through ISCC-NBS mappings.
- Build features for seasonal color analysis and forecasting.

## Data sources

### Vogue

Vogue ready-to-wear runway imagery has been collected for Spring 2024, Spring 2025, and Spring 2026 collections. The workflow includes collection metadata, designers, seasons, image URLs, local image paths, and media indexes.

### Instagram

Instagram data was collected for the project’s selected fashion, media, designer, and trend accounts. Records were cleaned, deduplicated, filtered for apparel relevance, expanded to carousel-media level, and linked to downloaded images where available.

### X

X posts were collected for the selected designer, fashion-media, and trend accounts. The workflow preserves tweet IDs, post URLs, timestamps, media indexes, image URLs, engagement fields, captions/text, and apparel-only media records.

## Data preparation

The preparation workflow includes:

1. Source-file ingestion and schema alignment.
2. Date-window filtering and season labeling.
3. Duplicate removal using post/media identifiers.
4. Carousel expansion into individual media records.
5. Apparel-only filtering.
6. Image downloading and local-path reconciliation.
7. Creation of compiled and platform-specific files.
8. Resumable checkpoints and logs for long-running processes.

The 2023 social-data extension uses the actual `created_at` year for filtering because some 2023 source files retain the earlier `SS2024` filename convention.

## Caption and text color extraction

Caption/text extraction uses the project-maintained color lexicon. The process:

- normalizes and matches color terms and multi-word shades;
- checks apparel context;
- handles hashtags separately;
- suppresses likely proper names, brands, music titles, and other false positives;
- records unmatched candidates and review reasons;
- maps matched lexicon colors to ISCC-NBS standard colors using the standard hex values and CIELAB/D65 plus CIEDE2000 distance.

Outputs are available at post level and media level in:

```text
Social_Color_Extractions/Caption_Text_To_Color/
```

## Computer-vision color extraction

The image pipeline follows this sequence:

1. Validate, orient, and resize the image.
2. Segment clothing with SegFormer-B2.
3. Keep garment/apparel pixels and exclude skin, hair, eyes, shoes, accessories, background, and unrelated foreground objects.
4. Apply conservative lighting normalization when needed.
5. Convert garment pixels from sRGB to CIELAB using the project color-conversion implementation.
6. Use adaptive K-means clustering to identify dominant garment shades.
7. Remove insignificant clusters and merge perceptually similar shades.
8. Apply hue-aware correction for low-saturation garment colors where the visual hue could otherwise be lost.
9. Calculate measured shade hex codes, color proportions, garment coverage, confidence, and quality flags.
10. Calculate the image-color prominence score as:

```text
prominence_score = color_proportion × garment_confidence
```

11. Map measured garment colors to the nearest ISCC-NBS standard color using CIEDE2000.

The latest platform color-extraction outputs contain measured shades, measured hex codes, ISCC-NBS shade names and hex codes, garment confidence, garment coverage, prominence, segmentation quality, lighting flags, hue-aware correction fields, and review indicators where available.

## AWS Lambda pipeline

The AWS Lambda implementation supports:

- resumable image uploads;
- apparel-only image indexes;
- batched SegFormer-B2 image processing;
- garment color extraction;
- confidence and prominence calculation;
- ISCC-NBS mapping;
- platform-specific and compiled exports.

The main implementation is in:

```text
AWS_Lambda_Pipeline/src/
AWS_Lambda_Pipeline/scripts/
AWS_Lambda_Pipeline/infra/
```

AWS credentials and deployment configuration are intentionally excluded from version control.

## Validation and benchmarking

The project includes manually reviewed benchmark sets for Vogue, Instagram, and X apparel images. The validation workflow supports comparison of:

- color-family agreement;
- ISCC-NBS agreement;
- CIEDE2000 shade error;
- garment-mask agreement;
- coverage and confidence differences.

An independent AI color-analysis process was also created for comparison and confidence checking. It is separate from the project pipeline and is not the production method.

## Forecasting preparation

Prepared forecasting components include:

- image and caption color counts by platform, brand, season, and shade;
- L3-to-L2/L1 fallback decisions for sparse shades;
- image/text aggregation and weighting outputs;
- engagement features for Instagram and X apparel posts;
- forecasting feature tables containing platform, brand, season, month, color hierarchy, media volume, engagement, coverage, and confidence fields.

The planned forecasting approach is to forecast sufficiently common L3 shades directly, group sparse shades into L2 or L1 parents, aggregate detailed predictions to broader L1 families, and compare those trends with retail data.

## Color standards

The project uses two related color layers:

- the project-maintained lexicon and canonical color tables for normalized project terminology;
- ISCC-NBS standard colors for standardized shade mapping and cross-source comparison.

Measured image colors remain the observed garment colors. ISCC-NBS values are mapped reference colors, not direct pixel detections.

Reference files include:

```text
color_canonical_tbl.csv
color_lexicon_tbl.csv
ISCC-NBS_Colour_Standard.csv
ISCC-NBS_All_Levels_PDF_Centroid_Mapping.csv
sRGBCentroidsForTheISCCNBSColourSystem.pdf
```

## Current limitations

- Some social-media scraping remains vulnerable to platform rate limits and browser-session restrictions.
- Social-media coverage depends on the accounts, date windows, accessible posts, and downloadable media available during collection.
- Segmentation can be less reliable for occluded, layered, patterned, metallic, or very low-contrast garments.
- Caption color extraction can still require review for ambiguous terms, materials, brands, names, and editorial language.
- Google Trends integration and final forecasting models remain downstream tasks.
- Generated datasets, downloaded images, temporary files, credentials, and runtime environments should not be committed to GitHub.

## Recommended repository policy

Commit source code, pipeline configuration templates, tests, documentation, and reference standards. Do not commit raw social-media downloads, generated workbooks, image folders, AWS credentials, `.env` files, virtual environments, browser profiles, build layers, or run-state files.

