BEGIN;

CREATE TEMP TABLE stage_editorial_ground_truth (
    feature_id uuid NOT NULL,
    editorial_label integer NOT NULL,
    label_source text,
    label_method text,
    notes text,
    annotated_at timestamptz
);

\copy stage_editorial_ground_truth (feature_id, editorial_label, label_source, label_method, notes, annotated_at) FROM 'files/stage5output_editorial_ground_truth_load_20261201.csv' WITH (FORMAT csv, HEADER true, NULL '')

DO $$
DECLARE
    v_rows integer;
    v_invalid_labels integer;
    v_invalid_features integer;
    v_duplicate_features integer;
    v_wrong_run integer;
BEGIN
    SELECT COUNT(*) INTO v_rows FROM stage_editorial_ground_truth;
    IF v_rows <> 5 THEN
        RAISE EXCEPTION 'Expected 5 editorial load rows, found %', v_rows;
    END IF;

    SELECT COUNT(*) INTO v_invalid_labels
    FROM stage_editorial_ground_truth
    WHERE editorial_label <> 1;
    IF v_invalid_labels <> 0 THEN
        RAISE EXCEPTION 'Initial editorial ingestion contains non-positive labels: %', v_invalid_labels;
    END IF;

    SELECT COUNT(*) INTO v_invalid_features
    FROM stage_editorial_ground_truth s
    LEFT JOIN public.engineered_features e ON e.feature_id = s.feature_id
    WHERE e.feature_id IS NULL;
    IF v_invalid_features <> 0 THEN
        RAISE EXCEPTION 'Editorial rows with missing feature IDs: %', v_invalid_features;
    END IF;

    SELECT COUNT(*) INTO v_wrong_run
    FROM stage_editorial_ground_truth s
    JOIN public.engineered_features e ON e.feature_id = s.feature_id
    WHERE e.run_id IS DISTINCT FROM 'bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7'::uuid;
    IF v_wrong_run <> 0 THEN
        RAISE EXCEPTION 'Editorial rows linked to a different feature run: %', v_wrong_run;
    END IF;

    SELECT COUNT(*) INTO v_duplicate_features
    FROM (
        SELECT feature_id
        FROM stage_editorial_ground_truth
        GROUP BY feature_id
        HAVING COUNT(*) > 1
    ) d;
    IF v_duplicate_features <> 0 THEN
        RAISE EXCEPTION 'Duplicate feature IDs in editorial load: %', v_duplicate_features;
    END IF;
END $$;

INSERT INTO public.editorial_ground_truth (
    feature_id, editorial_label, label_source, label_method, notes, annotated_at
)
SELECT
    feature_id,
    editorial_label,
    label_source,
    label_method,
    notes,
    COALESCE(annotated_at, now())
FROM stage_editorial_ground_truth
ON CONFLICT (feature_id)
DO UPDATE SET
    editorial_label = EXCLUDED.editorial_label,
    label_source = EXCLUDED.label_source,
    label_method = EXCLUDED.label_method,
    notes = EXCLUDED.notes,
    annotated_at = EXCLUDED.annotated_at;

UPDATE public.runs
SET finished_at = now(),
    params_json = params_json || jsonb_build_object(
        'published_rows', (SELECT COUNT(*) FROM stage_editorial_ground_truth),
        'positive_labels', (SELECT COUNT(*) FROM stage_editorial_ground_truth WHERE editorial_label = 1),
        'negative_labels', 0,
        'duplicate_feature_ids', 0,
        'invalid_feature_ids', 0,
        'publication_status', 'passed'
    ),
    notes = 'Stage 1 editorial ground truth ingestion completed with 5 confirmed-positive labels.'
WHERE run_id = 'c3700e37-8a6d-4d8a-a4a5-180df024dfcb';

COMMIT;
