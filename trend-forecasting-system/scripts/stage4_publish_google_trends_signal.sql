BEGIN;

CREATE TEMP TABLE stage_google_trends_signal (
    color_id bigint NOT NULL,
    window_start date NOT NULL,
    window_end date NOT NULL,
    runway_prominence real,
    social_score real,
    search_score real,
    diffusion_speed real,
    time_to_peak_days integer,
    persistence_metric real,
    confirmation_flag boolean NOT NULL,
    run_id uuid NOT NULL,
    source_observation_count integer NOT NULL,
    formula_version text NOT NULL
);

\copy stage_google_trends_signal (color_id, window_start, window_end, runway_prominence, social_score, search_score, diffusion_speed, time_to_peak_days, persistence_metric, confirmation_flag, run_id, source_observation_count, formula_version) FROM 'files/stage4output_google_trends_signal_20261201.csv' WITH (FORMAT csv, HEADER true, NULL '')

DO $$
DECLARE
    v_count integer;
    v_invalid integer;
    v_duplicate integer;
BEGIN
    SELECT COUNT(*) INTO v_count FROM stage_google_trends_signal;
    IF v_count <> 13 THEN
        RAISE EXCEPTION 'Expected 13 signal rows, found %', v_count;
    END IF;

    SELECT COUNT(*) INTO v_invalid
    FROM stage_google_trends_signal s
    LEFT JOIN public.color_canonical c ON c.color_id = s.color_id
    WHERE c.color_id IS NULL;
    IF v_invalid <> 0 THEN
        RAISE EXCEPTION 'Invalid canonical color IDs: %', v_invalid;
    END IF;

    SELECT COUNT(*) INTO v_duplicate
    FROM (
        SELECT color_id, window_start, window_end, run_id
        FROM stage_google_trends_signal
        GROUP BY color_id, window_start, window_end, run_id
        HAVING COUNT(*) > 1
    ) d;
    IF v_duplicate <> 0 THEN
        RAISE EXCEPTION 'Duplicate signal grains: %', v_duplicate;
    END IF;
END $$;

INSERT INTO public.trends_signal (
    color_id, window_start, window_end, runway_prominence, social_score,
    search_score, diffusion_speed, time_to_peak_days, persistence_metric,
    confirmation_flag, run_id
)
SELECT
    color_id, window_start, window_end, runway_prominence, social_score,
    search_score, diffusion_speed, time_to_peak_days, persistence_metric,
    confirmation_flag, run_id
FROM stage_google_trends_signal
ON CONFLICT (color_id, window_start, window_end, run_id)
DO UPDATE SET
    runway_prominence = EXCLUDED.runway_prominence,
    social_score = EXCLUDED.social_score,
    search_score = EXCLUDED.search_score,
    diffusion_speed = EXCLUDED.diffusion_speed,
    time_to_peak_days = EXCLUDED.time_to_peak_days,
    persistence_metric = EXCLUDED.persistence_metric,
    confirmation_flag = EXCLUDED.confirmation_flag;

UPDATE public.runs
SET finished_at = now(),
    params_json = params_json || jsonb_build_object(
        'published_rows', (SELECT COUNT(*) FROM stage_google_trends_signal),
        'invalid_color_rows', 0,
        'duplicate_grains', 0,
        'runway_prominence_rows', 0,
        'social_score_rows', 0,
        'search_score_rows', (SELECT COUNT(*) FROM stage_google_trends_signal),
        'publication_status', 'passed'
    ),
    notes = 'Stage 4 Google Trends signal published for the approved SS2025 feature window.'
WHERE run_id = '0a0f3293-1f3e-4830-8df4-420c10cae584';

COMMIT;
