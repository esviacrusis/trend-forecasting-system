"""Generate database predictions from a versioned trained model artifact.

Training belongs in train_trend_model.py. This module deliberately does not
call fit(); it loads a joblib artifact, scores engineered features, and writes
predictions to PostgreSQL.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import psycopg2
from psycopg2.extras import Json, execute_batch

from config import Config
from model_pipeline_common import (
    FEATURE_COLUMNS,
    MODEL_NAME,
    derive_adoption_curve,
    load_engineered_features,
    prepare_features,
)


PIPELINE_NAME = "model_predict"


def get_connection():
    return psycopg2.connect(**Config.from_env().db_connection_params())


def start_run(cursor, params: dict[str, Any], notes: str | None = None) -> str:
    cursor.execute(
        """
        INSERT INTO runs (pipeline_name, params_json, notes)
        VALUES (%s, %s::jsonb, %s)
        RETURNING run_id
        """,
        (PIPELINE_NAME, json.dumps(params), notes),
    )
    return str(cursor.fetchone()[0])


def end_run(cursor, run_id: str) -> None:
    cursor.execute(
        """
        UPDATE runs
        SET finished_at = now()
        WHERE run_id = %s
        """,
        (run_id,),
    )


def ensure_model_row(cursor, model_version: str, target_name: str) -> int:
    cursor.execute(
        """
        INSERT INTO models (name, task, version, source)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (name, task, version)
        DO UPDATE SET source = EXCLUDED.source
        RETURNING model_id
        """,
        (MODEL_NAME, target_name, model_version, "build_model_predictions.py"),
    )
    return int(cursor.fetchone()[0])


def download_s3_artifact(s3_key: str) -> Path:
    import boto3

    config = Config.from_env()
    bucket = config.s3_bucket or config.aws_bucket
    if not bucket:
        raise ValueError("Set S3_BUCKET or AWS_BUCKET_NAME to download the model artifact.")

    handle = tempfile.NamedTemporaryFile(suffix=".joblib", delete=False)
    handle.close()
    path = Path(handle.name)
    boto3.client("s3").download_file(bucket, s3_key, str(path))
    return path


def load_artifact(artifact_path: str | None = None, s3_key: str | None = None) -> dict[str, Any]:
    configured_path = artifact_path or os.getenv("MODEL_ARTIFACT_PATH", "artifacts/trend_model.joblib")
    temporary_path: Path | None = None
    path = Path(configured_path)

    if not path.exists():
        configured_s3_key = s3_key or os.getenv("MODEL_ARTIFACT_S3_KEY")
        if not configured_s3_key:
            raise FileNotFoundError(
                f"Model artifact not found at {path}. Provide --artifact-path or MODEL_ARTIFACT_S3_KEY."
            )
        temporary_path = download_s3_artifact(configured_s3_key)
        path = temporary_path

    try:
        artifact = joblib.load(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    if not isinstance(artifact, dict) or "pipeline" not in artifact:
        raise ValueError("Invalid model artifact: expected a dictionary containing pipeline.")
    if artifact.get("feature_columns") != FEATURE_COLUMNS:
        raise ValueError("Model artifact feature schema does not match the prediction code.")
    if not artifact.get("artifact_version"):
        raise ValueError("Model artifact is missing artifact_version.")
    if not artifact.get("target_name"):
        raise ValueError("Model artifact is missing target_name.")
    return artifact


def upsert_predictions(
    cursor,
    df: pd.DataFrame,
    model_id: int,
    model_version: str,
    run_id: str,
    feature_importance: dict[str, float],
) -> None:
    rows = []
    for _, row in df.iterrows():
        rows.append(
            (
                int(row["color_id"]),
                str(row["season"]),
                int(row["year"]),
                model_id,
            model_version,
                float(row["probability_high_impact"]),
                bool(row["predicted_label"]),
                str(row["predicted_adoption_curve"]),
                Json(feature_importance),
                run_id,
            )
        )

    cursor_sql = """
        INSERT INTO model_predictions (
            color_id,
            season,
            year,
            model_id,
            model_version,
            probability_high_impact,
            predicted_label,
            adoption_curve,
            feature_importance_json,
            run_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (color_id, season, year, model_version, run_id)
        DO UPDATE SET
            model_id = EXCLUDED.model_id,
            probability_high_impact = EXCLUDED.probability_high_impact,
            predicted_label = EXCLUDED.predicted_label,
            adoption_curve = EXCLUDED.adoption_curve,
            feature_importance_json = EXCLUDED.feature_importance_json
    """
    execute_batch(cursor, cursor_sql, rows, page_size=200)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-path", required=True)
    parser.add_argument("--s3-key", default=None)
    parser.add_argument("--feature-run-id", required=True)
    parser.add_argument("--season", required=True)
    parser.add_argument("--year", required=True, type=int)
    parser.add_argument("--target", default="editorial_label")
    args = parser.parse_args()

    artifact = load_artifact(args.artifact_path, args.s3_key)
    if artifact.get("target_name") != args.target:
        raise ValueError(
            f"Artifact target {artifact.get('target_name')} does not match requested target {args.target}."
        )
    pipeline = artifact["pipeline"]
    feature_importance = artifact.get("feature_importance", {})
    model_version = str(artifact["artifact_version"])

    with get_connection() as conn:
        with conn.cursor() as cursor:
            run_id = start_run(
                cursor,
                {
                    "model_name": MODEL_NAME,
                    "model_version": model_version,
                    "target_name": args.target,
                    "feature_run_id": args.feature_run_id,
                    "season": args.season,
                    "year": args.year,
                    "artifact_version": artifact.get("artifact_version"),
                    "artifact_created_at_utc": artifact.get("created_at_utc"),
                },
                notes="Prediction-only run using a versioned model artifact.",
            )
            model_id = ensure_model_row(cursor, model_version, args.target)
            conn.commit()

            try:
                features = load_engineered_features(conn, run_id=args.feature_run_id)
                if features.empty:
                    raise ValueError(
                        f"No rows found in engineered_features for run {args.feature_run_id}."
                    )
                features = features[
                    (features["season"] == args.season)
                    & (features["year"].astype(int) == args.year)
                ].copy()
                if features.empty:
                    raise ValueError(
                        f"Feature run {args.feature_run_id} has no {args.season} {args.year} rows."
                    )

                prepared = prepare_features(features)
                x = prepared[FEATURE_COLUMNS]
                probabilities = pipeline.predict_proba(x)[:, 1]
                prepared["probability_high_impact"] = probabilities
                prepared["predicted_label"] = probabilities >= 0.5
                prepared["predicted_adoption_curve"] = derive_adoption_curve(prepared)

                upsert_predictions(
                    cursor,
                    prepared,
                    model_id,
                    model_version,
                    run_id,
                    feature_importance,
                )
                summary = {
                    "row_count": int(len(prepared)),
                    "positive_predictions": int(prepared["predicted_label"].sum()),
                    "artifact_version": artifact.get("artifact_version"),
                    "target_name": args.target,
                    "feature_run_id": args.feature_run_id,
                    "season": args.season,
                    "year": args.year,
                }
                cursor.execute(
                    """
                    UPDATE runs
                    SET params_json = params_json || %s::jsonb
                    WHERE run_id = %s
                    """,
                    (json.dumps({"prediction_summary": summary}), run_id),
                )
                end_run(cursor, run_id)
                conn.commit()
                print(json.dumps({"run_id": run_id, **summary}, indent=2))
            except Exception:
                conn.rollback()
                raise


if __name__ == "__main__":
    main()
