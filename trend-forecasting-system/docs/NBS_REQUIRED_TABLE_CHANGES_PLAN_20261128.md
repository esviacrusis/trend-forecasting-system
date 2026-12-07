# NBS Required Database Table Changes Plan
## Document control
| Field | Value |
|---|---|
| Document date | 2026-11-28 |
| Document time | 22:42:13 PST |
| Purpose | Identify database changes required to carry ISCC NBS through runway, social, Google Trends, editorial, retail, feature, and prediction workflows |
| Execution status | Documentation only; no database changes executed |
## 1. Current live baseline
The live database already contains these NBS fields on `color_canonical`: `iscc_nbs_number`, `iscc_nbs_level1`, `iscc_nbs_level2`, and `iscc_nbs_level3`. All 183 canonical color records currently have populated NBS values. The compatibility `colors` relation and color views expose these fields.
The required pipeline tables are present: `runway_color_presence`, `social_posts`, `social_post_metrics`, `social_post_extractions`, `platform_color_signal`, `google_trends_timeseries`, `trends_signal`, `engineered_features`, `editorial_ground_truth`, `retail_product_colors`, and `model_predictions`.
The NBS values are not currently carried as explicit mapping metadata in those source, signal, feature, outcome, and prediction tables. Most tables rely on the existing `color_id` relationship.
## 2. Migration principles
- Preserve existing `color_id` values and foreign keys.
- Do not replace raw source color names, measured values, or original terms.
- Use `color_canonical` as the current NBS reference source.
- Do not create artificial L2/L3 values for Google Trends; Google Trends remains L1.
- Preserve L2/L3 detail for runway, social, editorial, and retail evidence.
- Store mapping status, confidence, reference version, and mapping version.
- Preserve `mapped`, `ambiguous`, and `unmapped` outcomes.
- Treat post-forecast editorial and retail records as validation outcomes unless explicitly approved as pre-cutoff inputs.
- Rebuild signals and features after approved remapping.
- Retrain and version the model after material taxonomy changes.
## 3. Table-by-table changes required
### `color_canonical`
Status: NBS reference fields already exist and are populated. Confirm identifier uniqueness, authoritative reference-data version, approved hierarchy, mapping status, review status, effective dates, and mapping version.
### `color_lexicon`
Add or govern mapping type, source type, review status, reference-data version, mapping version, effective dates, and confidence policy. Retain normalized terms for reproducible text matching.
### `color_hierarchy`
Confirm that parent-child relationships represent L1 → L2 → L3. Do not invent an L2 parent where the authoritative reference does not provide one.
### `runway_color_presence`
Retain `presence_id`, `show_id`, `look_id`, `color_id`, `source_level`, `prominence_score`, `occurrences`, `run_id`, and `created_at`. Add or derive L1/L2/L3 references, mapping status, mapping confidence or Delta E evidence, mapping version, and NBS reference-data version. Resolve Omar CSV `show_id`, `look_id`, internal `color_id`, and database `run_id` before insertion.
### `social_posts`
Keep this as the raw post table. Preserve original text, platform, account, created date, media references, and ingestion run. Do not add NBS color fields by default.
### `social_post_metrics`
Keep engagement observations at post level. No direct NBS color fields are required; metrics join to color extractions before platform aggregation.
### `social_post_extractions`
Add or preserve original term, normalized term, L1/L2/L3 mapping, mapping status, confidence, evidence type, mapping version, and NBS reference version. A normalized post-color mapping table is preferred over relying only on arrays.
### `platform_color_signal`
Add or preserve L1 and optional L2/L3 references, mapping status, confidence, mapping/reference versions, platform, date bucket, and processing run. Populate engagement, velocity, and persistence before model use.
### `google_trends_timeseries`
Preserve keyword, date, interest index, geography, category, time window, partial flag, source run, L1 color mapping, and mapping/reference versions. Retain rank-group or query-batch lineage when exports are combined.
### `trends_signal`
Preserve `color_id`, L1 mapping, keyword/query lineage, geography, category, window dates, search score, diffusion speed, time to peak, persistence, confirmation flag, source run, and mapping/reference versions. Do not average High/Mid/Low query groups without scale validation.
### `engineered_features`
Keep the common grain `L1 color × season × year × input window`. Add or preserve input cutoff, season, NBS reference version, mapping version, coverage/missingness, sustained-interest duration, persistence, peak interest, volatility, acceleration, and time-to-peak. Retain L2/L3 detail for diagnostics and supported predictions.
### `editorial_ground_truth`
Add or preserve original source term, mapped NBS level/identifier, mapping status/confidence, source date, outcome-window dates, forecast cutoff, and mapping/reference versions. Post-cutoff evidence must remain an outcome label, not a model input.
### `retail_product_colors`
Add or preserve original retail color name, retailer/product ID, observation or availability date, L1/L2/L3 mapping, mapping status/confidence, mapping/reference versions, availability status, and source run. The current product-color bridge is not sufficient for time-valid outcomes without an observation date.
### `model_predictions`
Add or preserve prediction level, L1/L2/L3 reference where supported, input cutoff, training season, prediction season, NBS reference version, mapping version, feature-set version, and model artifact version.
## 4. Required seasonal experiment
### SS2024 training
- Runway colors: September–October 2023.
- Instagram and Twitter/X: August 1–November 30, 2023.
- Google Trends: August 1–November 30, 2023.
- Editorial outcomes: January 1–July 31, 2024.
- Retail outcomes: January 1–July 31, 2024.
### SS2025 prediction and holdout validation
- Runway colors: September–October 2024.
- Instagram and Twitter/X: August 1–November 30, 2024.
- Google Trends: August 1–November 30, 2024.
- Editorial validation: January 1–July 31, 2025.
- Retail validation: January 1–July 31, 2025.
SS2025 editorial and retail records must remain unavailable to the model until after prediction.
## 5. Current implementation status
| Area | Status |
|---|---|
| Canonical NBS reference fields | Present and populated in `color_canonical` |
| NBS fields on runway/source/signal tables | Not propagated directly |
| Social raw posts and metrics | Date-complete for required windows; color mapping is downstream work |
| Google Trends raw timeseries | Table exists but currently empty |
| `trends_signal` | Present but incomplete for required SS2024/SS2025 windows |
| Editorial outcome labels | Table exists; date-safe outcome handling requires confirmation |
| Retail outcome labels | Not fully implemented |
| L2/L3 prediction metadata | Not propagated to prediction tables |
| NBS migration execution | Not executed against the live database |
## 6. Validation checklist
- [ ] Confirm live schema against every proposed field.
- [ ] Confirm authoritative NBS reference source and version.
- [ ] Confirm unique NBS identifiers and hierarchy relationships.
- [ ] Resolve ambiguous and unmapped source values.
- [ ] Create a controlled mapping/crosswalk release.
- [ ] Back up or snapshot affected tables.
- [ ] Apply additive migrations in non-production first.
- [ ] Validate row counts, foreign keys, mapping coverage, and null rates.
- [ ] Rebuild runway, social, and Google Trends signals.
- [ ] Rebuild `engineered_features`.
- [ ] Retrain and version the model.
- [ ] Validate SS2025 predictions against post-prediction editorial and retail outcomes.
This file is a change plan and implementation contract. It is not an executed migration and does not authorize production database writes.
