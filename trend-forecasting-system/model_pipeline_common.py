"""Shared feature preparation and artifact constants for model workflows."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd


MODEL_NAME = "rf_color_trend_v1"
MODEL_VERSION = "model3_rf_proxylabel_v2"

# total_mentions/social_mentions is intentionally excluded. In the current MVP,
# the proxy label is derived from a composite signal that must not include this
# same field as a model input.
FEATURE_COLUMNS = [
    "runway_looks_with_color",
    "runway_prominence_score",
    "editorial_mention_count",
    "editorial_weighted_score",
    "twitter_weighted_engagement",
    "instagram_weighted_engagement",
    "cross_platform_coverage",
    "avg_velocity_score",
    "avg_persistence_score",
    "google_trends_avg_index",
    "google_trends_acceleration",
    "time_to_peak_days",
    "search_peak",
    "sentiment_mean",
]


def safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or pd.isna(value):
            return default
        return float(value)
    except Exception:
        return default


def extract_json_feature(features_json: Any, key: str, default: float = 0.0) -> float:
    if features_json is None:
        return default
    if isinstance(features_json, str):
        try:
            features_json = json.loads(features_json)
        except (TypeError, ValueError):
            return default
    if not isinstance(features_json, dict):
        return default
    return safe_float(features_json.get(key), default)


def load_engineered_features(conn, run_id: str | None = None) -> pd.DataFrame:
    query = """
        SELECT
            ef.feature_id,
            ef.color_id,
            ef.season,
            ef.year,
            ef.feature_window_start,
            ef.feature_window_end,
            ef.runway_looks_with_color,
            ef.runway_prominence_score,
            ef.editorial_mention_count,
            ef.editorial_weighted_score,
            ef.twitter_weighted_engagement,
            ef.instagram_weighted_engagement,
            ef.cross_platform_coverage,
            ef.avg_velocity_score,
            ef.avg_persistence_score,
            ef.google_trends_avg_index,
            ef.google_trends_acceleration,
            ef.time_to_peak_days,
            ef.adoption_curve,
            ef.features_json,
            c.color_name
        FROM engineered_features AS ef
        JOIN colors AS c
          ON c.color_id = ef.color_id
        WHERE (%s IS NULL OR ef.run_id = %s::uuid)
        ORDER BY ef.year, ef.season, ef.color_id
    """
    return pd.read_sql(query, conn, params=(run_id, run_id))


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["search_peak"] = out["features_json"].apply(
        lambda value: extract_json_feature(value, "google_trends_peak_index")
    )
    out["sentiment_mean"] = out["features_json"].apply(
        lambda value: extract_json_feature(value, "avg_sentiment")
    )

    for column in FEATURE_COLUMNS:
        out[column] = pd.to_numeric(out[column], errors="coerce").fillna(0.0)
    return out


def derive_adoption_curve(df: pd.DataFrame) -> pd.Series:
    curves = []
    for _, row in df.iterrows():
        velocity = safe_float(row.get("avg_velocity_score"))
        persistence = safe_float(row.get("avg_persistence_score"))
        time_to_peak = safe_float(row.get("time_to_peak_days"))

        if velocity >= 0.75 and time_to_peak <= 7 and persistence < 0.45:
            curves.append("fast_spike")
        elif persistence >= 0.70 and time_to_peak >= 10:
            curves.append("slow_burn")
        elif 0.40 <= persistence < 0.70 and 7 <= time_to_peak <= 21:
            curves.append("steady")
        elif velocity >= 0.70 and persistence >= 0.70:
            curves.append("volatile")
        else:
            curves.append("unknown")
    return pd.Series(curves, index=df.index)
