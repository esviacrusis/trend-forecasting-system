"""AWS Lambda entry point for prediction-only trend scoring.

The handler intentionally does not connect to PostgreSQL or write prediction
rows. It accepts one engineered-feature record or a list of records, loads the
versioned model artifact, and returns prediction results.

Supported event shapes:

* Direct Lambda invocation: ``{"record": {...}}`` or ``{"records": [{...}]}``
* A single record directly as the event object
* API Gateway proxy events with a JSON ``body`` containing either shape above

The artifact can be packaged with the function by setting
``MODEL_ARTIFACT_PATH`` or downloaded from S3 with ``S3_BUCKET`` (or
``AWS_BUCKET_NAME``) and ``MODEL_ARTIFACT_S3_KEY``.
"""

from __future__ import annotations

import base64
import json
import os
import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from model_pipeline_common import (
    FEATURE_COLUMNS,
    MODEL_VERSION,
    derive_adoption_curve,
    prepare_features,
)


def _json_body(event: dict[str, Any]) -> dict[str, Any]:
    """Return the decoded payload for direct or API Gateway invocation."""
    body = event.get("body")
    if body is None:
        return event
    if isinstance(body, dict):
        return body
    if not isinstance(body, str):
        raise ValueError("event.body must be a JSON string or object")
    if event.get("isBase64Encoded"):
        body = base64.b64decode(body).decode("utf-8")
    payload = json.loads(body)
    if not isinstance(payload, dict):
        raise ValueError("event body must decode to a JSON object")
    return payload


def _records_from_event(event: dict[str, Any]) -> list[dict[str, Any]]:
    payload = _json_body(event)
    if "records" in payload:
        records = payload["records"]
    elif "record" in payload:
        records = [payload["record"]]
    else:
        records = [payload]

    if not isinstance(records, list) or not records:
        raise ValueError("Provide one record or a non-empty records list")

    normalized: list[dict[str, Any]] = []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Each prediction record must be a JSON object")
        record = dict(record)
        nested_features = record.pop("features", None)
        if nested_features is not None:
            if not isinstance(nested_features, dict):
                raise ValueError("record.features must be a JSON object")
            nested_features = dict(nested_features)
            nested_features.update(record)
            record = nested_features
        for column in FEATURE_COLUMNS:
            record.setdefault(column, 0.0)
        record.setdefault("features_json", {})
        normalized.append(record)
    return normalized


def _artifact_path_from_environment() -> tuple[str, str | None]:
    local_path = os.getenv("MODEL_ARTIFACT_PATH", "artifacts/trend_model.joblib")
    s3_key = os.getenv("MODEL_ARTIFACT_S3_KEY")
    return local_path, s3_key


def _download_artifact(s3_key: str) -> Path:
    import boto3

    bucket = os.getenv("S3_BUCKET") or os.getenv("AWS_BUCKET_NAME")
    if not bucket:
        raise ValueError("Set S3_BUCKET or AWS_BUCKET_NAME for S3 artifact loading")

    handle = tempfile.NamedTemporaryFile(suffix=".joblib", delete=False)
    handle.close()
    path = Path(handle.name)
    boto3.client("s3").download_file(bucket, s3_key, str(path))
    return path


@lru_cache(maxsize=2)
def _load_artifact_cached(local_path: str, s3_key: str | None) -> dict[str, Any]:
    path = Path(local_path)
    temporary_path: Path | None = None
    if not path.exists():
        if not s3_key:
            raise FileNotFoundError(
                f"Model artifact not found at {path}; set MODEL_ARTIFACT_S3_KEY for S3 loading"
            )
        temporary_path = _download_artifact(s3_key)
        path = temporary_path

    try:
        artifact = joblib.load(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    if not isinstance(artifact, dict) or "pipeline" not in artifact:
        raise ValueError("Invalid model artifact: expected a dictionary containing pipeline")
    if artifact.get("feature_columns") != FEATURE_COLUMNS:
        raise ValueError("Model artifact feature schema does not match the prediction code")
    if artifact.get("artifact_version") != MODEL_VERSION:
        raise ValueError("Model artifact version does not match the prediction code")
    return artifact


def load_artifact() -> dict[str, Any]:
    """Load and validate the configured model artifact."""
    return _load_artifact_cached(*_artifact_path_from_environment())


def predict_records(records: list[dict[str, Any]], artifact: dict[str, Any]) -> list[dict[str, Any]]:
    """Score records and return JSON-serializable prediction dictionaries."""
    source = pd.DataFrame(records)
    prepared = prepare_features(source)
    pipeline = artifact["pipeline"]
    probabilities = pipeline.predict_proba(prepared[FEATURE_COLUMNS])[:, 1]
    prepared["probability_high_impact"] = probabilities
    prepared["predicted_label"] = probabilities >= 0.5
    prepared["predicted_adoption_curve"] = derive_adoption_curve(prepared)

    metadata_columns = ("color_id", "color_name", "season", "year")
    predictions: list[dict[str, Any]] = []
    for index, row in prepared.iterrows():
        result: dict[str, Any] = {
            key: row[key]
            for key in metadata_columns
            if key in prepared.columns and pd.notna(row[key])
        }
        result.update(
            {
                "probability_high_impact": float(row["probability_high_impact"]),
                "predicted_label": bool(row["predicted_label"]),
                "predicted_adoption_curve": str(row["predicted_adoption_curve"]),
            }
        )
        predictions.append(result)
    return predictions


def _response(status_code: int, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """AWS Lambda handler for prediction-only model execution."""
    del context  # Reserved for AWS runtime metadata; unused in this phase.
    try:
        records = _records_from_event(event)
        artifact = load_artifact()
        predictions = predict_records(records, artifact)
        return _response(
            200,
            {
                "model_version": artifact.get("artifact_version", MODEL_VERSION),
                "prediction_count": len(predictions),
                "predictions": predictions,
            },
        )
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        return _response(400, {"error": str(exc)})
    except Exception as exc:  # Keep Lambda response JSON-compatible for first testing.
        return _response(500, {"error": f"Prediction failed: {exc}"})


__all__ = ["lambda_handler", "load_artifact", "predict_records"]
