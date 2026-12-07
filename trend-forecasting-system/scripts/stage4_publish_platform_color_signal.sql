\set ON_ERROR_STOP on

BEGIN;

CREATE TEMP TABLE stage4_platform_color_signal_load (
    platform_id smallint,
    color_id bigint,
    time_bucket_start date,
    time_bucket_end date,
    mention_count bigint,
    weighted_engagement real,
    velocity_score real,
    persistence_score real,
    avg_sentiment real,
    lead_lag_index real,
    spike_flag boolean,
    run_id uuid
);

\copy stage4_platform_color_signal_load FROM 'files/stage4input_platform_color_signal_load_20261201.csv' WITH (FORMAT csv, HEADER true)

INSERT INTO public.platform_color_signal (
    platform_id,
    color_id,
    time_bucket_start,
    time_bucket_end,
    mention_count,
    weighted_engagement,
    velocity_score,
    persistence_score,
    avg_sentiment,
    lead_lag_index,
    spike_flag,
    run_id
)
SELECT
    platform_id,
    color_id,
    time_bucket_start,
    time_bucket_end,
    mention_count,
    weighted_engagement,
    velocity_score,
    persistence_score,
    avg_sentiment,
    lead_lag_index,
    spike_flag,
    run_id
FROM stage4_platform_color_signal_load
ON CONFLICT (platform_id, color_id, time_bucket_start, run_id)
DO UPDATE SET
    time_bucket_end = EXCLUDED.time_bucket_end,
    mention_count = EXCLUDED.mention_count,
    weighted_engagement = EXCLUDED.weighted_engagement,
    velocity_score = EXCLUDED.velocity_score,
    persistence_score = EXCLUDED.persistence_score,
    avg_sentiment = EXCLUDED.avg_sentiment,
    lead_lag_index = EXCLUDED.lead_lag_index,
    spike_flag = EXCLUDED.spike_flag;

COMMIT;
