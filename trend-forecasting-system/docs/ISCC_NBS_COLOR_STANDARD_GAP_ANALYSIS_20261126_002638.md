# ISCC NBS Color Standard Integration Gap Analysis

## Document control

| Field | Value |
|---|---|
| Document version | 1.2 |
| Generated date | 2026-11-26 |
| Generated time | 01:09:43 PST |
| Revision date | 2026-11-27 |
| Revision time | 02:11:16 PST |
| Revision note | Finalized SS2024 training and SS2025 temporal holdout design, validation windows, and implementation-status caveat |
| System snapshot date | 2026-11-26 |
| Repository state | Working-tree snapshot; uncommitted changes may be present |
| Assessed scope | Color standardization through engineered features and model training |

This analysis describes the repository, implementation files, source-data handoffs, and design decisions as inspected or discussed on 2026-11-26. Later code, database, reference-data, or model changes may invalidate individual findings and should result in a new dated revision.

## Purpose

This document defines the technical gap between the current color implementation and an ISCC NBS-centered color system. It focuses only on color standardization and the downstream effects that reach signal aggregation, engineered features, and model training.

The recommended direction is to make ISCC NBS the authoritative external color standard while preserving the application’s internal relational key and existing macro-level color rollups. The integration should be phased and validated before historical data or forecasting models are rebuilt.

## Scope

### In scope

- ISCC NBS reference data and identifiers
- Canonical color storage and aliases
- RGB, sRGB, CIELAB, and perceptual color matching
- Computer-vision color assignment
- Natural-language color-term assignment
- Color confidence and unmapped outcomes
- Color-level signal aggregation
- Engineered feature regeneration
- Training-data migration and model validation
- L1/L2/L3 alignment across source systems
- Editorial and retail outcome validation
- Seasonal windows from September through June of the following year

### Out of scope

- Vogue-image scanning, garment detection, and computer-vision ingestion into the database; Omar owns this upstream workflow for the current phase.
- General model architecture redesign
- Sentiment-model redesign
- Garment-shape or silhouette classification
- Mood-board UI redesign
- Deployment architecture
- Non-color data-source changes

### Upstream CV ownership and integration boundary

For the current implementation phase, Vogue-image scanning and computer-vision ingestion are owned by Omar. That upstream workflow will extract the image-level or garment-level color observations and persist them in the agreed database tables.

This ISCC NBS work will read those persisted observations from the database rather than implement or replace the upstream image-scanning workflow. The following remain in scope because they define the integration contract:

- Required database fields for raw RGB, CIELAB, color proportion, and source metadata
- ISCC NBS mapping fields and mapping status
- Reference-data version and processing-run identifiers
- Validation of records received from the upstream CV process
- Rebuilding color signals, engineered features, and model-training data from the database

The boundary should be documented and tested as:

`Omar CV ingestion → agreed database contract → ISCC NBS mapping and downstream analytics`

## Executive conclusion

The repository has a useful foundation for the integration: a canonical color table, a compatibility `colors` view, a color lexicon, hierarchy support, CIELAB fields, and downstream tables keyed by `color_id`.

It is not yet an ISCC NBS implementation. The current seed contains a curated 40-color taxonomy, the active CV path uses Euclidean distance in CIELAB rather than CIEDE2000, and the active NLP path uses a hard-coded five-color lexicon instead of the database lexicon. Computer-vision segmentation is also still a full-image placeholder, which limits the reliability of any color measurements.

The recommendation is therefore sound as a target architecture, but the documentation and implementation should distinguish clearly between existing scaffolding, required ISCC NBS work, and later model-impact work. The common modeling grain should be L1 because Google Trends is available only at the broad color-family level. L2 and L3 detail should be retained for source analysis, explanation, and validation.

## Current implementation baseline

### Canonical color storage

`database/color_lexicon/001_create_color_lexicon_schema.sql` creates `color_canonical` with:

- Internal `color_id`
- Canonical display name
- Broad color family
- Representative HEX value
- Representative CIELAB values
- Optional legacy synonyms
- Creation timestamp

The same migration creates a compatibility `colors` view over `color_canonical`. This is useful for preserving existing application queries while the implementation migrates toward the canonical table.

The schema also includes:

- `color_lexicon` for aliases and normalized terms
- `color_hierarchy` for broader-to-specific rollups
- `color_lab_mapping_rules` for candidate CIELAB regions

### Current taxonomy

`database/color_lexicon/002_seed_canonical_colors.sql` seeds 40 custom colors. These are application-level color names such as Black, Cobalt Blue, Butter Yellow, and Rose Pink. They are not a complete ISCC NBS reference set and should not be described as official ISCC NBS colors without a documented crosswalk.

### Current CV path

The image-scanning and garment-segmentation implementation is upstream of this work and is not being changed in the current phase. The repository’s existing `cv_pipeline.py` is treated as an implementation reference and gap indicator, not as the deliverable for this ISCC NBS work.

`cv_pipeline.py` currently:

1. Loads an image.
2. Uses a full-image mask as a segmentation fallback.
3. Converts RGB pixels to OpenCV CIELAB.
4. Clusters pixels using KMeans.
5. Maps each cluster to the nearest canonical color using ordinary Euclidean distance in LAB.
6. Stores the resulting internal color ID and raw color measurements.

The mapping function does not currently use CIEDE2000, the `color_lab_mapping_rules` table, a maximum-distance threshold, or an explicit unmapped state.

The image-processing function also contains unresolved execution dependencies: `look_id`, `run_id`, and `model_id` are passed to garment insertion without being defined within the function. This must be resolved before CV-generated color observations can be treated as reliable production data.

### Current NLP path

`nlp_social_posts.py` uses a hard-coded dictionary containing five concepts:

- Cobalt Blue
- Butter Yellow
- Cherry Red
- Sage Green
- Jet Black

It performs phrase matching and then resolves canonical names through the legacy `colors` view. It does not currently load `color_lexicon`, use database normalization, apply confidence weights, or distinguish ambiguous terms from high-confidence terms.

### Current downstream path

The system already uses `color_id` as the shared key across:

- Social post extractions
- Platform color signals
- Runway color presence
- Engineered features
- Model predictions
- Trend insights

This reduces the amount of downstream schema redesign required. However, changing the taxonomy changes the meaning and distribution of the rows grouped by `color_id`.

## Target ISCC NBS architecture

### Identifier strategy

Use two identifiers with different responsibilities:

| Identifier | Responsibility |
|---|---|
| `color_id` | Stable internal database key used by foreign keys and application joins |
| `iscc_nbs_number` | Governed external standard identifier for the ISCC NBS color |

`color_id` should not be recycled. The ISCC NBS number should be unique and should be treated as the authoritative standard reference.

The schema should also retain:

- Official ISCC NBS name
- Macro color category
- Reference CIELAB values and reference color space
- sRGB/HEX display values
- Source and version of the reference data
- Alias provenance
- Mapping status

### Mapping outcomes

Every observation should resolve to one of these states:

1. `mapped` — an ISCC NBS color was assigned within the approved threshold.
2. `ambiguous` — multiple candidates are close or contextual evidence conflicts.
3. `unmapped` — no candidate is sufficiently close or no approved text mapping exists.

An exact-looking ISCC NBS label should not be emitted when the observation is outside the approved confidence or distance threshold.

### Source-of-truth rule

CV and NLP must resolve through the same canonical color service or database contract. They may use different evidence, but they must return the same standard identifiers and mapping status.

### L1, L2, and L3 alignment

The hierarchy is required to align detailed color observations with Google Trends. Google Trends is available at L1 only, while Vogue, social media, editorial, and retail sources may contain L1, L2, or L3 information.

The target relationship is:

```text
Vogue L3/L2 observations ─┐
Social L3/L2 observations ─┤
Editorial L3/L2 evidence ─┤→ roll up to L1 → engineered_features
Retail L3/L2 evidence ────┤
Google Trends L1 ──────────┘
```

- L1 is the broad color family and the common modeling grain.
- L2 is an intermediate shade or hue group.
- L3 is the exact ISCC NBS color block.

Google Trends must remain an L1 source. It should not be expanded into artificial L2 or L3 values. Detailed L2/L3 observations should roll up to L1 for cross-source feature engineering while remaining available for reporting and diagnostics.

### Preservation of L2 and L3 predictions

Using L1 as the common modeling grain does not mean discarding L2 or L3 observations or predictions. A garment detected at L2 or L3 must retain its detailed NBS identifiers and parent relationships to L1. The system should support:

- L1 predictions for the common cross-source model and Google Trends comparison.
- L2 predictions or rollups when observation coverage and validation support reliable intermediate-level modeling.
- L3 predictions, diagnostics, and garment-level explanations when the evidence supports that precision.

Each detailed observation should therefore preserve the L3 identifier, L2 parent, L1 parent, mapping status, confidence or color distance, and reference-data version. If a detailed level is too sparse for a reliable prediction, the system should report the parent-level result with an explicit coverage or confidence indicator rather than emit false precision.

### Source-specific ingestion architecture

Each source should retain a raw or staging representation before producing its standardized signal table:

```text
Vogue/CV output → staging/reference data → runway_color_presence
Social posts → social_posts → social_post_extractions → platform_color_signal
Google Trends → staging/reference data → trends_signal
Editorial articles → staging/reference data → editorial_ground_truth
Retail products → staging/reference data → retail color observations
```

All predictive source signals converge in `engineered_features`. Editorial and retail records are normally outcome or validation data and should not enter the model inputs when they occur after the forecast cutoff.

### Seasonal window and leakage boundary

The operating dataset is organized around a fashion-season window from September through June of the following year, rather than a simple calendar year. Each source record and derived feature should carry a season, season year, observation date, window start, window end, and processing run.

The temporal design should separate:

- Pre-forecast inputs: Vogue, Instagram/Twitter, and Google Trends.
- Post-forecast outcomes: editorial confirmation and retail adoption.

The forecast cutoff must be recorded so that later editorial or retail evidence cannot leak into model features.

## Gap matrix

| Area | Current state | ISCC NBS requirement | Gap |
|---|---|---|---|
| Reference set | 40 custom colors | Complete governed ISCC NBS reference set | High |
| Standard identifier | Internal `color_id` only | Internal key plus ISCC NBS number | High |
| Reference provenance | Representative values without standard versioning | Versioned source and reference-space metadata | High |
| Hierarchy alignment | Current taxonomy has broad families but no defined L1/L2/L3 modeling contract | Preserve L3 detail and roll all sources to L1 for modeling | High |
| CV distance | Euclidean LAB distance | CIEDE2000 or documented approved matcher | High |
| CV segmentation | Full-image fallback mask | Valid garment segmentation before color measurement | High |
| CV uncertainty | Always selects nearest color | Thresholded mapped/ambiguous/unmapped result | High |
| LAB rules | Seeded rectangular rules are not used by active CV mapping | Calibrated rules or documented centroid matcher | High |
| NLP lexicon | Five hard-coded concepts | Database-driven ISCC NBS alias lexicon | High |
| NLP confidence | No confidence output | Alias confidence and review handling | High |
| Historical data | Existing rows use the current taxonomy | Versioned remapping or controlled crosswalk | High |
| Source ingestion | Source-specific handoffs are not consistently formalized | Staging plus source-specific normalized signal tables | Medium |
| Source vocabulary | Slang, marketing terms, and Pantone are mixed with canonical names | Versioned crosswalk with source type and confidence | High |
| Seasonal alignment | Current code uses season/year but does not enforce a September–June model window | Explicit forecast and outcome windows | High |
| Signal aggregation | Aggregates by current `color_id` | Rebuild at ISCC NBS and macro-category grains | Medium |
| Feature generation | Operates by `color_id` | Regenerate after remapping | Medium |
| Model training | Uses color-aggregated rows and proxy labels | Retrain and revalidate after taxonomy migration | Medium |
| Outcome validation | Editorial is separate ground truth; retail implementation is incomplete | Validate forecasts with future editorial and retail evidence | High |
| UI/reporting | Displays internal color names | Display official names, IDs, and confidence where relevant | Medium |

## Implementation readiness decisions

The following enhancements are high-confidence design decisions and can be incorporated without waiting for application-specific calibration.

### High-confidence enhancements

#### Lexicon quarantine and triage

New slang, marketing terms, retailer terms, editorial terms, and Pantone references should not be permanently mapped as soon as they are detected. They should enter a review queue first:

```text
Unmapped term detected → lexicon_triage → human review → approved ISCC NBS crosswalk
```

The triage record should preserve the original term, source, frequency, proposed mapping, confidence, reviewer, decision, and mapping version.

#### Additive schema migration

ISCC NBS fields should be added without dropping or recycling the existing internal `color_id`. Existing foreign-key relationships should remain stable where the actual database constraints support that behavior. Raw source values and prior mappings should be preserved for remapping and audit.

Exact DDL should be prepared only after confirming the live database schema. The design should support an ISCC NBS number, official name, hierarchy level, reference-data version, mapping status, and mapping version.

#### Explicit hierarchy responsibilities

The documentation should treat the hierarchy as follows:

- L1: common modeling and cross-source comparison level
- L2: intermediate analytical level
- L3: detailed ISCC NBS reporting and diagnostic level

Google Trends remains an L1 source. Vogue, social, editorial, and retail observations may retain L2/L3 detail and should roll up to L1 for common feature engineering. UI swatches, diagnostic views, and future mood-board outputs may display L2/L3 detail without changing the L1 model grain.

#### Mapping provenance

Every mapping should preserve:

- Original source term or measured color
- Target ISCC NBS identifier and level
- Mapping status
- Confidence or Delta E value
- Mapping version
- Reference-data version
- Review status

#### Source staging and validation

Each source should retain raw or staging data before its normalized signal table is populated. This applies to Vogue/CV output, social posts, Google Trends, editorial articles, and retail products. Each source handoff should carry a run ID, source identifier, observation date, and validation result.

#### Editorial and retail integration directive

Editorial and retail datasets must be incorporated into the NBS integration as governed color-mapping and outcome-validation sources. They must use the same approved ISCC NBS reference data, hierarchy, and crosswalk policy as computer vision, social media, and Google Trends.

The integration must:

- Preserve the original editorial term, retail color name, Pantone value, measured color, product identifier, source, and observation date.
- Map source values through the governed crosswalk while retaining the target ISCC NBS identifier, hierarchy level, mapping type, confidence or color distance, mapping status, reviewer, and mapping version.
- Keep editorial and retail records that occur after the forecast cutoff separate from predictive features; use them for outcome validation, evaluation labels, and post-forecast reporting.
- Permit editorial or retail records to become predictive inputs only when their timestamps are before the forecast cutoff and the modeling decision explicitly authorizes them.
- Roll detailed editorial and retail observations to L1 for common evaluation with Google Trends while preserving L2/L3 detail for diagnostics and reporting.

#### Unmatched and ambiguous color terms

Source color names must not be forced into an exact ISCC NBS classification when the evidence does not support that precision. Mapping outcomes must use explicit statuses:

- `mapped`: an approved exact or sufficiently confident mapping exists.
- `ambiguous`: multiple candidates remain plausible, or contextual evidence conflicts; the record requires review or may be used only at an approved broader rollup.
- `unmapped`: no approved candidate exists; retain the record for triage and future remapping but exclude it from color-specific features unless an explicit fallback policy is approved.

The original source value must never be overwritten. Unmapped and ambiguous records must remain visible in coverage, quality, and validation reports. A review queue should preserve the proposed mapping, candidate alternatives, confidence or distance values, reviewer decision, effective date, and mapping version. Only approved mappings may contribute to detailed L2/L3 signals; an ambiguous record may contribute to an L1 family only when that family-level assignment is separately approved and documented.

### Requires validation before adoption

The following items should remain documented as validation requirements rather than final implementation constants.

#### CIEDE2000 thresholds

Candidate thresholds such as Delta E 2000 less than or equal to 2.0 for high confidence and values above 5.0 for review or unmapped treatment may be evaluated, but they should be calibrated against reviewed garment images and approved reference examples. They must not be treated as universal final thresholds without evidence.

#### Color-space parameters

The project must confirm the reference illuminant, white point, observer angle, RGB transfer function, conversion library, and rounding rules before mandating parameters such as D65 and the 2-degree standard observer. OpenCV, PyTorch, and database conversions must be tested against the approved reference dataset.

#### L1 category count and ISCC NBS numbering

The document must not assume a fixed L1 category count or invent numbered examples such as a specific ISCC NBS color number and name. These values must come from the authoritative ISCC NBS reference dataset. Omar’s current output shows observed L1 families and shade names but does not provide the complete stable numeric reference key.

#### Seasonal buffer assumptions

The September–November predictor window and February–June/July validation window should be confirmed against the project calendar. The December/January manufacturing, ordering, and shipping buffer, including any 10–16 week lead-time assumption, requires business-owner or source-data validation before becoming a formal rule.

#### Foreign-key compatibility

The claim that existing foreign keys will remain unbroken must be verified against the live database. The repository contains compatibility-view logic and expected table contracts, but it does not contain complete authoritative DDL for every downstream table.

## Required technical changes

### 1. Establish the ISCC NBS reference dataset

Create a versioned source dataset containing the approved ISCC NBS colors. The import process should validate:

- Unique ISCC NBS identifiers
- Unique official names
- Required macro categories
- Valid CIELAB ranges
- Valid sRGB/HEX values
- Source version and provenance
- Stable internal IDs for existing records where a crosswalk is approved

The current 40-color seed should be treated as an application taxonomy or compatibility layer until each color is explicitly mapped to an ISCC NBS record.

### 2. Add a governed crosswalk

Create an explicit crosswalk between current custom colors and ISCC NBS records. Each mapping should include:

- Existing `color_id`
- ISCC NBS identifier
- Mapping type: exact, approximate, family-level, or unresolved
- Confidence
- Reviewer or source
- Effective date
- Notes for ambiguous terms

Some existing names will not have a one-to-one relationship with an ISCC NBS color. Those should not be silently assigned an exact standard label.

### 3. Standardize color-space handling

Document the color-space assumptions for every step:

- Input image color space
- sRGB transfer-function handling
- White point
- CIELAB conversion library and parameters
- Reference illuminant
- CIEDE2000 implementation
- Rounding and precision

The color values used for matching must be generated under the same assumptions as the reference dataset. Otherwise, a formally correct distance calculation can still produce inconsistent assignments.

RGB is still required for image input, display, and source preservation, but it should not be the primary perceptual matching space. The recommended responsibilities are:

- RGB/sRGB: image input, display, and raw observation retention
- CIELAB: normalized reference and observation representation
- CIEDE2000: perceptual comparison and mapping distance
- ISCC NBS: final governed classification

Lighting, white balance, compression, display settings, and textile reflectance can change RGB values. The database should therefore preserve the raw RGB/HEX values while recording the color-space assumptions used to produce CIELAB and CIEDE2000 values.

### 3A. Govern source vocabulary and cross-standard mappings

Slang, marketing terms, editorial names, and Pantone codes are source vocabulary, not automatically ISCC NBS canonical values. Use a separate alias/crosswalk structure with:

- Original term or code
- Source type, such as slang, marketing, editorial, retailer, or Pantone
- Normalized term
- Target ISCC NBS ID and level
- Mapping type: exact, approximate, family-level, or unresolved
- Confidence and review status
- Source, effective date, and mapping version

Terms such as “oxblood,” “nude,” “wine,” “stone,” and “sage” may be context-dependent. Pantone-to-ISCC NBS mappings should be treated as cross-standard approximations and should retain both the Pantone code and the ISCC NBS target.

### 4. Implement thresholded CV matching

The CV matcher should return at least:

- Raw RGB and CIELAB observation
- Best ISCC NBS candidate
- CIEDE2000 distance
- Second-best candidate and distance
- Mapping status
- Mapping version
- Color proportion

The threshold should be calibrated against labeled garment images. The existing rectangular rules may be retained as candidate filters, but they should not be treated as validated ISCC NBS boundaries without evidence.

### 5. Connect NLP to the governed lexicon

Replace the hard-coded NLP dictionary with database-backed lookup using normalized terms. The NLP result should preserve:

- Original term
- Normalized term
- ISCC NBS identifier
- Confidence weight
- Source category
- Context or review status

Terms such as “nude,” “wine,” “stone,” or “sage” should be reviewed because their meaning can vary by context and application domain.

### 6. Preserve raw observations

Do not overwrite raw RGB, LAB, text term, or original taxonomy values during migration. Store the new ISCC NBS assignment alongside the raw observation and mapping metadata. This supports recalculation when the reference data or matcher is improved.

### 6A. Vogue/CV handoff

Omar owns Vogue image scanning and CV ingestion for the current phase. Omar’s output is image/color-level data and should be retained in a staging or reference table before aggregation.

The operational flow is:

```text
Omar CV output → staging/reference data → runway_color_presence
                 → engineered_features → model_predictions
```

`runway_color_presence` should contain the run/show/look context needed for aggregation, including a governed color ID, season, year, prominence, and source run. If the upstream file has image keys but not explicit `show_id` or `look_id`, those relationships must be resolved before insertion. `garments` and `garment_colors` are lower-level CV tables and are outside the current implementation responsibility unless garment-level reprocessing is required.

### 6B. Social media text and image evidence

Instagram and Twitter/X should preserve text and image evidence separately:

```text
Raw posts → social_posts
             ├→ social_post_extractions from text
             ├→ image color observations, when available
             └→ social_post_metrics for engagement measures
                         ↓
                  platform_color_signal
```

`social_post_metrics` should hold post-level engagement measurements such as likes, comments, shares, views, reposts, or impressions. Those metrics should be joined with color extractions before platform-level aggregation. Text and image evidence should retain an evidence type so the system does not silently treat them as the same observation.

### 6C. Google Trends

Google Trends should remain an L1 source:

```text
Google Trends export/API → staging/reference data → trends_signal
                         → engineered_features → model_predictions
```

The normalized `trends_signal` record should preserve the original search term, geography, category, date window, source run, L1 color ID, search score, acceleration, and time-to-peak. Broad search terms should not be assigned artificial L2 or L3 values.

### 6D. Editorial and retail outcomes

Editorial and retail data should normally validate future model outcomes rather than become inputs to the same forecast.

Editorial flow:

```text
Editorial articles → staging → term extraction/crosswalk → editorial_ground_truth
```

Retail flow:

```text
Retail products → staging → color/Pantone crosswalk → retail color observations
```

Both sources should map detailed terms to L3 where possible and roll up to L1 for evaluation. They may become predictive inputs only when their timestamps fall before the forecast cutoff and the modeling decision explicitly includes them.

Editorial and retail integration is therefore a required part of the NBS implementation contract, but it does not authorize those datasets to enter the model automatically. The feature-building process must classify each record as pre-forecast evidence or post-forecast validation before it is eligible for `engineered_features`.

### Supervised-training dataset design

For the SS2024 training example, the recommended temporal design is:

```text
Inputs:
  NBS/L1-L3 runway colors: September–October 2023
  Instagram signals: August 1–November 30, 2023
  Twitter/X signals: August 1–November 30, 2023
  Google Trends signals: August 1–November 30, 2023

Targets/outcomes:
  Editorial color evidence: January 1–July 31, 2024
  Retail color evidence: January 1–July 31, 2024
```

The model should learn whether the runway and input-period color-interest pattern is followed by later editorial and retail evidence. The training cutoff for this example is November 30, 2023. Editorial and retail observations from January through July 2024 must not be included in the input features.

Editorial and retail targets should initially remain separate (`editorial outcome`, `retail outcome`, and, if approved, a documented combined outcome). This preserves the distinction between editorial attention and commercial/retail presence. A combined target must not conceal missing coverage or differences in source behavior.

This timeline is valid only for a model intended to make a prediction after the November 30 input window. If the operational forecast is intended immediately after the runway shows, the social and Google Trends windows must be truncated at that earlier forecast cutoff. The cutoff used for every training row must be recorded and enforced to prevent temporal leakage.

### Finalized SS2024-to-SS2025 experiment

The project’s initial supervised-learning experiment uses SS2024 for training and SS2025 for future-season prediction and holdout validation:

```text
SS2024 training season:
  Runway colors:       September–October 2023
  Social/search input: August 1–November 30, 2023
  Outcome evidence:   January 1–July 31, 2024

SS2025 holdout season:
  Runway colors:       September–October 2024
  Social/search input: August 1–November 30, 2024
  Validation evidence: January 1–July 31, 2025
```

The model is trained using SS2024 input features and SS2024 editorial/retail outcomes. It then generates SS2025 predictions using only SS2025 runway, Instagram, Twitter/X, and Google Trends data from the input period. SS2025 editorial and retail evidence remains reserved until after prediction and is used to check whether the predictions were correct.

The SS2025 result is a temporal holdout validation, not an in-sample result. It should be reported separately for editorial outcomes, retail outcomes, and any approved combined outcome. The evaluation record must retain the season, input cutoff, outcome window, NBS reference-data version, mapping version, source coverage, and missingness.

This two-season experiment is an initial validation design rather than definitive evidence of production generalization. Additional seasons should be added before making strong claims about future-season accuracy.

### Current implementation boundary

The repository contains partial support for this design, but the current implementation does not yet fully enforce the finalized experiment. Exact season-specific input windows, complete NBS mapping, retail outcome integration, sustained-interest time-series metrics, and outcome-based training remain implementation work. The existing model path still uses a proxy label unless an approved supervised outcome-training workflow is added.

Migration `009_add_nbs_mapping_metadata.sql` adds the database scaffolding for this design, but it has not been executed against a live database. Live-schema reconciliation, migration execution, backfill, and validation remain separate controlled steps.

### Sustained-interest time-series patterns

For each NBS color at the applicable modeling level, the system should generate a time-series profile for the input period. The profile is both a diagnostic graph and a source for derived model features; the graph itself is not the target label.

The derived pattern features should describe, where available:

- average and peak interest;
- growth rate and acceleration;
- active duration and time above a defined threshold;
- persistence after the peak;
- time to peak;
- volatility and repeated spikes;
- cross-platform agreement between Instagram, Twitter/X, and Google Trends.

These measures may support documented pattern classifications such as `fast_spike`, `slow_burn`, `steady`, `volatile`, or `unknown`. Thresholds must be calibrated and versioned; they must not be treated as universal constants without evidence. The later editorial and retail periods evaluate whether the input-period pattern was followed by downstream color evidence.

### 7. Rebuild color signals

After CV and NLP remapping, rebuild:

- `runway_color_presence`
- `social_post_extractions`
- `platform_color_signal`
- Any trend or search color tables

Signals should be available at both the detailed ISCC NBS level and a stable macro-category level. Macro rollups are important because many individual ISCC NBS colors may have sparse observations.

### 8. Regenerate engineered features

Rebuild `engineered_features` from the remapped observations. The feature columns can remain structurally similar, but their values and row coverage will change. In particular, the following are affected:

- Runway prominence
- Runway look counts
- Platform coverage
- Engagement
- Velocity
- Persistence
- Search metrics
- Sentiment averages
- Adoption-curve classification
- Sustained-interest duration, persistence, peak timing, and volatility

### 9. Retrain and validate the model

The model should be retrained after the color migration. Existing model artifacts should not be reused as if their training rows had the same meaning.

Validation should compare:

- Pre-migration model performance
- Post-migration ISCC NBS model performance
- Macro-category model performance
- Coverage and sparsity by ISCC NBS color
- Stability of the top-ranked colors
- Results with and without unmapped observations

The current model uses color-level rows as training examples but does not directly encode `color_id` in the feature vector. Therefore, the model architecture may not need major redesign, but the training distribution and proxy labels will change when the color taxonomy changes.

The desired learning pattern is:

```text
Pre-forecast Vogue + social + Google Trends signals
                         ↓
                 L1 engineered features
                         ↓
                    model forecast
                         ↓
Post-forecast editorial confirmation + retail adoption
                         ↓
                 outcome validation/labels
```

The current repository still uses a composite proxy label rather than a fully observed future editorial/retail outcome label. This distinction must be recorded in each model artifact and resolved before claiming that the model has learned actual market outcomes.

## Migration and versioning strategy

### Recommended phases

#### Phase 0: Freeze and document the baseline

- Record current taxonomy and row counts.
- Record current model artifact version and metrics.
- Preserve current mappings and raw observations.

#### Phase 1: Load and validate ISCC NBS reference data

- Load the versioned reference set.
- Validate identifiers, names, color-space values, and provenance.
- Add the ISCC NBS key without changing downstream behavior.

#### Phase 2: Build and review the crosswalk

- Map current custom colors and aliases.
- Mark approximate and unresolved mappings explicitly.
- Review ambiguous terms and near-neighbor colors.

#### Phase 3: Run parallel mapping

- Produce legacy and ISCC NBS assignments from the same raw observations.
- Compare coverage, disagreement, and distance distributions.
- Review a fixed golden set of images and text examples.

#### Phase 4: Rebuild signals and features

- Recalculate color-level aggregates.
- Recalculate macro-category rollups.
- Rebuild engineered features.

#### Phase 5: Retrain and approve the model

- Train a new versioned artifact.
- Compare performance with the baseline.
- Review sparsity and calibration.
- Approve the new artifact only after color-mapping quality gates pass.

## Acceptance criteria

The integration should not be considered complete until:

- Every approved standard record has a unique ISCC NBS identifier.
- Every approved standard record has an explicit L1/L2/L3 position or documented hierarchy relationship.
- L1 is the common modeling grain and Google Trends is not assigned artificial L2/L3 detail.
- CV and NLP use the same standard reference source.
- Every mapping stores distance or confidence metadata.
- Unmapped and ambiguous observations are preserved rather than forced into a color.
- The CV path uses a documented perceptual matching method.
- The NLP path uses the governed database lexicon.
- Raw observations remain available for remapping.
- Historical migration results are reproducible.
- Color-level and macro-category signals are both available.
- L2/L3 observations and supported predictions are retained alongside L1 rollups.
- Vogue, social, Google Trends, editorial, and retail source handoffs preserve source-specific provenance.
- The September–June seasonal window and forecast cutoff are explicit.
- The supervised-training input and outcome windows are explicit for each training row.
- Sustained-interest graphs and derived time-series features use only data available before the forecast cutoff.
- Engineered features are regenerated after migration.
- The model is retrained and its artifact version records the color-reference version.
- A golden validation set demonstrates acceptable mapping coverage and error rates.

## Implementation change log

| Change ID | Date/time | Area | Change | Status | Validation/next action |
|---|---|---|---|---|---|
| NBS-001 | 2026-11-27 02:11 PST | Documentation | Finalized SS2024 training and SS2025 temporal holdout design | Documented | Preserve the cutoff and outcome windows in each training/evaluation record |
| NBS-002 | 2026-11-27 02:11 PST | Database schema | Added `database/color_lexicon/009_add_nbs_mapping_metadata.sql` with additive NBS identity, hierarchy metadata, mapping status/version fields, triage queue, conditional downstream fields, retail observation fields, sustained-interest feature fields, and prediction provenance fields | Migration authored; not executed | Review against the live PostgreSQL schema before execution; then run migration validation and controlled backfill |

The migration preserves existing `color_id` values and does not delete or rename existing tables. Conditional downstream changes are applied only when the named table exists. The migration intentionally does not populate official ISCC NBS reference values or claim that source records are mapped; those are governed data-loading and review activities.

## Key risks

### False precision

An exact ISCC NBS label can appear authoritative even when the image, lighting, fabric, compression, or text context does not support that level of precision. Thresholds and unmapped states are essential.

### Taxonomy sparsity

Moving from 40 custom colors to a much finer standard can reduce observations per color. Macro rollups and minimum-sample rules should be part of the analytics design.

### Cross-source level mismatch

Google Trends is available at L1 while other sources may contain L2 or L3 detail. Comparing these sources without a documented rollup will create false differences. Model features and validation metrics should use L1, while detailed levels remain available for explanation.

### Historical comparability

Old and new color assignments may not be directly comparable. The migration must preserve taxonomy and mapping versions.

### Reference-data uncertainty

Representative digital color values are not automatically equivalent to measured textile color under controlled lighting. The reference-data source and calibration limits must be documented.

### Model-label drift

If proxy labels are calculated from ranked color signals, changing the taxonomy can change the labels even when the underlying fashion activity has not changed. Model comparisons must therefore include label-distribution checks.

### Outcome leakage

Editorial and retail evidence that occurs after the forecast cutoff must not be used to build the forecast features. It should be retained as outcome validation unless the modeling design explicitly uses pre-cutoff records.

## Final recommendation

Proceed with a focused ISCC NBS color-standardization project, but treat the current repository as a partial foundation rather than an implemented standard. Keep the existing internal `color_id` for relational continuity, add governed ISCC NBS L1/L2/L3 identifiers, preserve raw observations, use L1 as the common modeling grain, run source-specific mappings in parallel where needed, and retrain the forecasting model only after the remapped feature dataset has passed coverage, leakage, and quality checks.
