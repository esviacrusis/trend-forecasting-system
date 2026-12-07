# Retail Stage 4 Output — Validated NBS-Aligned Dataset

**Database action:** CSV publication only; no database ingestion.

## 1. Published dataset

- Input Stage 3 rows: **181,721**
- Validated mapped rows aggregated: **47,474**
- Unresolved rows retained for review: **134,247**
- Published NBS/SS2025 grains: **31**
- Aggregate key: `iscc_nbs_number + season + year`
- Declared observation period: **2025-01-01 through 2025-07-31**

## 2. Publication controls

- Only valid NBS IDs from the 267-row canonical reference were published.
- Unresolved source terms were excluded from the NBS aggregate and retained in a separate audit CSV.
- Original source terms and product-level lineage remain available in prior stage outputs.
- The 2026 scrape timestamp remains collection metadata; the declared SS2025 period is carried explicitly.
- The output is ready for downstream feature engineering subject to the model's temporal leakage policy.

## 3. Next step

Retail staging is complete. Any database ingestion or integration into `engineered_features` is a separate downstream implementation step.
