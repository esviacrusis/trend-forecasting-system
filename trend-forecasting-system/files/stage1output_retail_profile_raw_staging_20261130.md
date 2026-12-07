# Retail Stage 1 Output — Profile and Raw Staging

**Run date:** 2026-11-30  
**Scope:** `public.retail_products` and `public.retail_product_colors`  
**Database action:** Read-only profiling and export; no database changes

## 1. Stage 1 decision

Stage 1 is complete. The retail source tables are structurally usable for NBS color staging, and a raw color-level staging projection was exported with source lineage preserved.

The data has two different dates that must not be conflated: the source dataset is declared to cover **January 1 through July 31, 2025**, while the records were technically scraped from **August 21, 2026 through September 16, 2026**. The current database schema stores `scraped_at` but does not store the claimed retail observation period as a separate field. Therefore, SS2025 coverage is accepted as a source-period declaration, subject to provenance confirmation, rather than inferred from `scraped_at`.

The file may proceed to NBS normalization and mapping. Its records may be labeled as SS2025 `Y` evidence only with an explicit period-basis field or documented source evidence indicating that the products represent the January–July 2025 validation window. The 2026 `scraped_at` value must be retained as collection metadata and must not replace the observation period.

## 2. Source table profile

| Table | Rows | Purpose |
|---|---:|---|
| `retail_products` | 212,047 | Product-level retail observations |
| `retail_product_colors` | 181,721 | Product-to-color observations |

Additional coverage:

- Products represented in `retail_product_colors`: **179,273**
- Products without a color row: **32,774**
- Unique raw color terms: **3,996**
- Blank color terms: **0**
- Duplicate normalized product/color pairs: **2**
- Product-level duplicate IDs: **0**

## 3. Schema findings

### `retail_products`

Available fields:

    product_id uuid NOT NULL
    retailer text NOT NULL
    url text NOT NULL
    product_name text NULL
    scraped_at timestamptz NOT NULL
    raw_json_s3_uri text NULL
    run_id uuid NULL
    source_product_id text NOT NULL
    source_run_id text NOT NULL

### `retail_product_colors`

Available fields:

    product_id uuid NOT NULL
    color_text text NOT NULL

Stage 1 observations:

- `product_id` joins successfully for the 181,721 color rows exported.
- `color_text` is populated for all color rows.
- `product_name` is blank for 27 products.
- `run_id` is NULL for all 212,047 products.
- `source_run_id` has 4 distinct values and is available for lineage.
- `source_product_id` is populated and has 205,025 distinct values.
- No observation date exists in `retail_product_colors`; timing is inherited from `retail_products.scraped_at`.

## 4. Temporal findings

| Retailer | Products | First scrape | Last scrape |
|---|---:|---|---|
| SHEIN | 131,179 | 2026-08-25 | 2026-08-25 |
| Target | 56,538 | 2026-09-16 | 2026-09-16 |
| H&M | 11,721 | 2026-08-21 | 2026-08-21 |
| target.com | 7,886 | 2026-09-16 | 2026-09-16 |
| Zara | 4,723 | 2026-09-03 | 2026-09-03 |

Overall scrape range: **2026-08-21 through 2026-09-16**.

Technical scrape-date test:

    2025-01-01 <= scraped_at < 2025-08-01: 0 products

Interpretation: this result is expected because `scraped_at` records 2026 collection dates. It does not disprove the declared SS2025 source coverage.

## 5. Raw staging output

The corresponding CSV contains 181,721 joined product-color rows and adds:

    source_row_identifier
    source_table
    source_color_text
    staging_stage
    staging_status

The original source fields are retained. No NBS mapping or normalization was applied in Stage 1.

## 6. Stage 1 exit criteria

| Check | Result |
|---|---|
| Table grain documented | Pass |
| Product/color lineage preserved | Pass |
| Raw color field identified | Pass: `retail_product_colors.color_text` |
| Observation date identified | Pass: `retail_products.scraped_at` |
| Source color terms nonblank | Pass |
| SS2025 period declared by source | Pass: January 1–July 31, 2025 |
| SS2025 period stored in database fields | **Gap: no observation-period field** |
| Raw staging CSV created | Pass: 181,721 rows |
| Database changes performed | No |

## 7. Next stage

Proceed to **Stage 2 — Normalize and map colors to NBS**. Preserve both dates: the declared SS2025 observation window and the 2026 scrape timestamp. Add period provenance before final `Y` validation.
