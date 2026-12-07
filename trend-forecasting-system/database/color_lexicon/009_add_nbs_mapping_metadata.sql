-- ============================================================================
-- File: 009_add_nbs_mapping_metadata.sql
-- Purpose: Additive ISCC NBS metadata and mapping-review support.
-- Dependencies: 001_create_color_lexicon_schema.sql and the existing project
--               source/feature tables where present.
-- Safety: Does not delete, rename, recycle, or rewrite existing color_id
--         values. Downstream table extensions are conditional because the
--         repository does not contain one authoritative DDL for every table.
-- Execution: Review against the live database before execution. This file has
--            not been executed by this change.
-- ============================================================================

BEGIN;

-- --------------------------------------------------------------------------
-- 1) Canonical NBS identity on the stable color dimension
-- --------------------------------------------------------------------------

ALTER TABLE public.color_canonical
    ADD COLUMN IF NOT EXISTS iscc_nbs_number TEXT,
    ADD COLUMN IF NOT EXISTS iscc_nbs_name TEXT,
    ADD COLUMN IF NOT EXISTS nbs_level TEXT,
    ADD COLUMN IF NOT EXISTS nbs_mapping_status TEXT NOT NULL DEFAULT 'unmapped',
    ADD COLUMN IF NOT EXISTS nbs_reference_version TEXT,
    ADD COLUMN IF NOT EXISTS nbs_mapping_version TEXT,
    ADD COLUMN IF NOT EXISTS nbs_review_status TEXT NOT NULL DEFAULT 'pending',
    ADD COLUMN IF NOT EXISTS nbs_effective_from DATE,
    ADD COLUMN IF NOT EXISTS nbs_effective_to DATE;

DO $migration$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.color_canonical'::regclass
          AND conname = 'ck_color_canonical_nbs_level'
    ) THEN
        ALTER TABLE public.color_canonical
            ADD CONSTRAINT ck_color_canonical_nbs_level
            CHECK (nbs_level IS NULL OR nbs_level IN ('L1', 'L2', 'L3'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.color_canonical'::regclass
          AND conname = 'ck_color_canonical_nbs_mapping_status'
    ) THEN
        ALTER TABLE public.color_canonical
            ADD CONSTRAINT ck_color_canonical_nbs_mapping_status
            CHECK (nbs_mapping_status IN ('mapped', 'ambiguous', 'unmapped'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.color_canonical'::regclass
          AND conname = 'ck_color_canonical_nbs_review_status'
    ) THEN
        ALTER TABLE public.color_canonical
            ADD CONSTRAINT ck_color_canonical_nbs_review_status
            CHECK (nbs_review_status IN ('pending', 'approved', 'rejected', 'needs_review'));
    END IF;
END
$migration$;

CREATE UNIQUE INDEX IF NOT EXISTS uq_color_canonical_iscc_nbs_number
    ON public.color_canonical (iscc_nbs_number)
    WHERE iscc_nbs_number IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_color_canonical_nbs_level_status
    ON public.color_canonical (nbs_level, nbs_mapping_status, color_id);

COMMENT ON COLUMN public.color_canonical.iscc_nbs_number IS
    'Governed ISCC NBS identifier; nullable until an approved reference crosswalk exists.';
COMMENT ON COLUMN public.color_canonical.nbs_level IS
    'NBS hierarchy level: L1 common modeling family, L2 intermediate group, or L3 detailed color block.';
COMMENT ON COLUMN public.color_canonical.nbs_mapping_status IS
    'Mapping disposition: mapped, ambiguous, or unmapped.';

-- --------------------------------------------------------------------------
-- 2) NBS governance metadata for aliases and CV rules
-- --------------------------------------------------------------------------

ALTER TABLE public.color_lexicon
    ADD COLUMN IF NOT EXISTS mapping_type TEXT NOT NULL DEFAULT 'exact',
    ADD COLUMN IF NOT EXISTS review_status TEXT NOT NULL DEFAULT 'pending',
    ADD COLUMN IF NOT EXISTS reference_data_version TEXT,
    ADD COLUMN IF NOT EXISTS mapping_version TEXT,
    ADD COLUMN IF NOT EXISTS effective_from DATE,
    ADD COLUMN IF NOT EXISTS effective_to DATE;

DO $migration$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.color_lexicon'::regclass
          AND conname = 'ck_color_lexicon_mapping_type'
    ) THEN
        ALTER TABLE public.color_lexicon
            ADD CONSTRAINT ck_color_lexicon_mapping_type
            CHECK (mapping_type IN ('exact', 'approximate', 'family_level', 'unresolved'));
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.color_lexicon'::regclass
          AND conname = 'ck_color_lexicon_review_status'
    ) THEN
        ALTER TABLE public.color_lexicon
            ADD CONSTRAINT ck_color_lexicon_review_status
            CHECK (review_status IN ('pending', 'approved', 'rejected', 'needs_review'));
    END IF;
END
$migration$;

ALTER TABLE public.color_lab_mapping_rules
    ADD COLUMN IF NOT EXISTS mapping_version TEXT,
    ADD COLUMN IF NOT EXISTS reference_data_version TEXT,
    ADD COLUMN IF NOT EXISTS review_status TEXT NOT NULL DEFAULT 'pending';

-- --------------------------------------------------------------------------
-- 3) Review queue for ambiguous and unmapped source values
-- --------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS public.color_mapping_triage (
    triage_id BIGSERIAL PRIMARY KEY,
    source_type TEXT NOT NULL,
    source_record_id TEXT,
    original_value TEXT NOT NULL,
    normalized_value TEXT,
    proposed_color_id BIGINT REFERENCES public.color_canonical(color_id) ON UPDATE RESTRICT ON DELETE RESTRICT,
    proposed_iscc_nbs_number TEXT,
    proposed_nbs_level TEXT,
    mapping_status TEXT NOT NULL DEFAULT 'unmapped',
    mapping_type TEXT NOT NULL DEFAULT 'unresolved',
    confidence REAL,
    color_distance REAL,
    reviewer TEXT,
    review_decision TEXT,
    review_notes TEXT,
    reference_data_version TEXT,
    mapping_version TEXT,
    effective_from DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    reviewed_at TIMESTAMPTZ,
    CONSTRAINT ck_color_mapping_triage_status
        CHECK (mapping_status IN ('mapped', 'ambiguous', 'unmapped')),
    CONSTRAINT ck_color_mapping_triage_type
        CHECK (mapping_type IN ('exact', 'approximate', 'family_level', 'unresolved')),
    CONSTRAINT ck_color_mapping_triage_confidence
        CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 1),
    CONSTRAINT ck_color_mapping_triage_nbs_level
        CHECK (proposed_nbs_level IS NULL OR proposed_nbs_level IN ('L1', 'L2', 'L3'))
);

CREATE INDEX IF NOT EXISTS idx_color_mapping_triage_review
    ON public.color_mapping_triage (mapping_status, source_type, created_at);

CREATE INDEX IF NOT EXISTS idx_color_mapping_triage_original
    ON public.color_mapping_triage (normalized_value);

-- --------------------------------------------------------------------------
-- 4) Conditional downstream extensions
-- --------------------------------------------------------------------------

DO $migration$
DECLARE
    table_name TEXT;
    downstream_tables TEXT[] := ARRAY[
        'runway_color_presence',
        'social_post_extractions',
        'platform_color_signal',
        'trends_signal',
        'retail_product_colors',
        'editorial_color_mentions',
        'editorial_ground_truth',
        'engineered_features',
        'model_predictions'
    ];
BEGIN
    FOREACH table_name IN ARRAY downstream_tables LOOP
        IF to_regclass(format('public.%s', table_name)) IS NOT NULL THEN
            EXECUTE format(
                'ALTER TABLE public.%I
                   ADD COLUMN IF NOT EXISTS nbs_l1_color_id BIGINT,
                   ADD COLUMN IF NOT EXISTS nbs_l2_color_id BIGINT,
                   ADD COLUMN IF NOT EXISTS nbs_l3_color_id BIGINT,
                   ADD COLUMN IF NOT EXISTS nbs_mapping_status TEXT NOT NULL DEFAULT ''unmapped'',
                   ADD COLUMN IF NOT EXISTS nbs_mapping_confidence REAL,
                   ADD COLUMN IF NOT EXISTS nbs_mapping_version TEXT,
                   ADD COLUMN IF NOT EXISTS nbs_reference_version TEXT',
                table_name
            );
        END IF;
    END LOOP;
END
$migration$;

-- Generic checks are intentionally added only to tables that exist. Foreign
-- keys are deferred to a live-schema review because some historical tables
-- use different key names or array-based color storage.

DO $migration$
BEGIN
    IF to_regclass('public.retail_product_colors') IS NOT NULL THEN
        ALTER TABLE public.retail_product_colors
            ADD COLUMN IF NOT EXISTS observed_at DATE,
            ADD COLUMN IF NOT EXISTS observation_source TEXT,
            ADD COLUMN IF NOT EXISTS availability_status TEXT;
    END IF;

    IF to_regclass('public.editorial_ground_truth') IS NOT NULL THEN
        ALTER TABLE public.editorial_ground_truth
            ADD COLUMN IF NOT EXISTS outcome_window_start DATE,
            ADD COLUMN IF NOT EXISTS outcome_window_end DATE,
            ADD COLUMN IF NOT EXISTS forecast_cutoff DATE;
    END IF;

    IF to_regclass('public.engineered_features') IS NOT NULL THEN
        ALTER TABLE public.engineered_features
            ADD COLUMN IF NOT EXISTS input_cutoff DATE,
            ADD COLUMN IF NOT EXISTS sustained_interest_duration_days INTEGER,
            ADD COLUMN IF NOT EXISTS sustained_interest_score REAL,
            ADD COLUMN IF NOT EXISTS interest_peak_score REAL,
            ADD COLUMN IF NOT EXISTS interest_volatility_score REAL,
            ADD COLUMN IF NOT EXISTS nbs_feature_level TEXT NOT NULL DEFAULT 'L1',
            ADD COLUMN IF NOT EXISTS nbs_reference_version TEXT,
            ADD COLUMN IF NOT EXISTS nbs_mapping_version TEXT;
    END IF;

    IF to_regclass('public.model_predictions') IS NOT NULL THEN
        ALTER TABLE public.model_predictions
            ADD COLUMN IF NOT EXISTS prediction_level TEXT NOT NULL DEFAULT 'L1',
            ADD COLUMN IF NOT EXISTS input_cutoff DATE,
            ADD COLUMN IF NOT EXISTS training_season TEXT,
            ADD COLUMN IF NOT EXISTS prediction_season TEXT,
            ADD COLUMN IF NOT EXISTS nbs_reference_version TEXT,
            ADD COLUMN IF NOT EXISTS nbs_mapping_version TEXT;
    END IF;
END
$migration$;

COMMIT;
