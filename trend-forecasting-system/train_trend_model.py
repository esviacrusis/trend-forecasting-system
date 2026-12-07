"""Train, evaluate, and persist the forecasting model artifact.

This is the training-side workflow. Prediction and database persistence are
handled by build_model_predictions.py after this script creates an artifact.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import psycopg2
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import Config
from model_pipeline_common import (
    FEATURE_COLUMNS,
    MODEL_NAME,
    MODEL_VERSION,
    load_engineered_features,
    prepare_features,
)


OUTCOME_TARGETS = {"editorial_label", "retail_adoption_label"}
OUTCOME_POLICY_VERSIONS = {
    "editorial_label": "editorial_complete_approved_article_universe_v2_20261204",
    "retail_adoption_label": "retail_presence_approved_coverage_v2_20261204",
}


def outcome_model_version(target: str) -> str:
    if target == "proxy":
        return MODEL_VERSION
    return f"model4_rf_{target.replace('_label', '')}_v1"


def get_connection():
    return psycopg2.connect(**Config.from_env().db_connection_params())


def build_proxy_score(df: pd.DataFrame) -> pd.Series:
    """Build the MVP proxy without using total_mentions.

    AS-IS baseline — 2026-12-01 22:00 PST:
    This proxy is not the authoritative editorial/retail outcome label. It
    remains available for comparison until outcome-label governance and an
    outcome-based training mode are implemented.
    """
    return (
        0.20 * df["runway_prominence_score"].rank(pct=True)
        + 0.12 * df["runway_looks_with_color"].rank(pct=True)
        + 0.18 * df["cross_platform_coverage"].rank(pct=True)
        + 0.16 * (
            df["twitter_weighted_engagement"]
            + df["instagram_weighted_engagement"]
        ).rank(pct=True)
        + 0.14 * df["avg_velocity_score"].rank(pct=True)
        + 0.12 * df["avg_persistence_score"].rank(pct=True)
        + 0.06 * df["google_trends_avg_index"].rank(pct=True)
        + 0.02 * df["google_trends_acceleration"].rank(pct=True)
    )


def add_proxy_label(df: pd.DataFrame) -> pd.DataFrame:
    """Add the interim top-30-percent proxy label.

    TO-BE note — 2026-12-01 22:00 PST:
    Editorial ground truth and retail adoption will be joined as post-cutoff
    Y labels in a controlled training/evaluation dataset. They are not added
    to the pre-forecast engineered_features X vector by this function.
    """
    out = prepare_features(df)
    out["proxy_score"] = build_proxy_score(out)
    threshold = out["proxy_score"].quantile(0.70)
    out["is_high_impact"] = (out["proxy_score"] >= threshold).astype(int)

    if out["is_high_impact"].nunique() < 2:
        threshold = out["proxy_score"].median()
        out["is_high_impact"] = (out["proxy_score"] >= threshold).astype(int)
    if out["is_high_impact"].nunique() < 2:
        raise ValueError("Proxy label contains only one class; more feature rows are required.")
    return out


def load_outcome_training_frame(
    conn,
    feature_run_id: str,
    outcome_dataset_path: str,
    target: str,
) -> pd.DataFrame:
    """Join one governed outcome target to the frozen X feature run."""
    if target not in OUTCOME_TARGETS:
        raise ValueError(f"Unsupported outcome target: {target}")

    outcome = pd.read_csv(outcome_dataset_path, dtype=str, keep_default_na=False)
    required = {"feature_id", "run_id", target}
    missing = required.difference(outcome.columns)
    if missing:
        raise ValueError(f"Outcome dataset is missing required columns: {sorted(missing)}")
    outcome = outcome[outcome["run_id"] == feature_run_id].copy()
    outcome[target] = pd.to_numeric(outcome[target], errors="coerce")
    outcome = outcome[outcome[target].notna()].copy()
    if outcome.empty:
        raise ValueError(f"No non-null {target} labels found for feature run {feature_run_id}.")
    if outcome["feature_id"].duplicated().any():
        raise ValueError("Outcome dataset contains duplicate feature_id values.")

    features = load_engineered_features(conn, run_id=feature_run_id)
    joined = features.merge(
        outcome[["feature_id", target]],
        on="feature_id",
        how="inner",
        validate="one_to_one",
    )
    if len(joined) != len(outcome):
        raise ValueError("Some governed outcome rows could not be linked to engineered_features.")
    return joined


def build_model(model_kind: str = "random_forest") -> Pipeline:
    if model_kind == "logistic_regression":
        return Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("model", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
            ]
        )
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=300,
                    max_depth=6,
                    min_samples_leaf=2,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )


def split_by_time(df: pd.DataFrame):
    years = sorted(int(year) for year in df["year"].dropna().unique())
    if len(years) < 2:
        return df.index, df.index, False

    train_years = years[:-1]
    train_mask = df["year"].isin(train_years)
    test_mask = df["year"].isin([years[-1]])
    return df.index[train_mask], df.index[test_mask], True


def evaluate(model, x_test: pd.DataFrame, y_test: pd.Series) -> dict[str, float | None]:
    probabilities = model.predict_proba(x_test)[:, 1]
    labels = (probabilities >= 0.5).astype(int)
    metrics: dict[str, float | None] = {
        "f1": float(f1_score(y_test, labels, zero_division=0)),
        "roc_auc": None,
    }
    if y_test.nunique() > 1:
        metrics["roc_auc"] = float(roc_auc_score(y_test, probabilities))
    return metrics


def train_artifact(
    df: pd.DataFrame,
    target: str = "proxy",
) -> tuple[dict[str, Any], dict[str, Any]]:
    if target == "proxy":
        labeled = add_proxy_label(df)
        y = labeled["is_high_impact"].astype(int)
        label_definition = "top 30 percent of composite proxy score; excludes total_mentions from model inputs"
    else:
        labeled = prepare_features(df)
        y = labeled[target].astype(int)
        if y.nunique() < 2:
            raise ValueError(
                f"Target {target} contains only one class ({sorted(y.unique().tolist())}); "
                "approved negative-label coverage is required before supervised training."
            )
        label_definition = f"governed outcome target: {target}"

    x = labeled[FEATURE_COLUMNS]
    train_index, test_index, has_holdout = split_by_time(labeled)

    x_train, y_train = x.loc[train_index], y.loc[train_index]
    x_test, y_test = x.loc[test_index], y.loc[test_index]
    if y_train.nunique() < 2:
        raise ValueError("Time-based training split contains only one class.")

    benchmark_model = build_model("logistic_regression")
    benchmark_model.fit(x_train, y_train)
    benchmark_metrics = (
        evaluate(benchmark_model, x_test, y_test)
        if has_holdout
        else {"f1": None, "roc_auc": None}
    )

    production_model = build_model("random_forest")
    production_model.fit(x_train, y_train)
    production_metrics = (
        evaluate(production_model, x_test, y_test)
        if has_holdout
        else {"f1": None, "roc_auc": None}
    )

    # Refit only the selected production model on all available rows for the
    # artifact. The benchmark is used for comparison and is not deployed.
    production_model.fit(x, y)
    estimator = production_model.named_steps["model"]
    feature_importance = dict(zip(FEATURE_COLUMNS, estimator.feature_importances_.tolist()))

    artifact = {
        "artifact_type": "trend_forecasting_model",
        "artifact_version": outcome_model_version(target),
        "model_name": MODEL_NAME,
        "pipeline": production_model,
        "feature_columns": FEATURE_COLUMNS,
        "target_name": target,
        "label_definition": label_definition,
        "outcome_policy_version": None if target == "proxy" else OUTCOME_POLICY_VERSIONS[target],
        "validation": {
            "method": "last-year holdout" if has_holdout else "none; single-year MVP dataset",
            "production_model": "random_forest",
            "benchmark": {
                "model": "logistic_regression",
                "metrics": benchmark_metrics,
            },
            "production": {
                "model": "random_forest",
                "metrics": production_metrics,
            },
            "row_count": int(len(labeled)),
        },
        "feature_importance": feature_importance,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    return artifact, {
        "benchmark": benchmark_metrics,
        "production": production_metrics,
    }


def upload_to_s3(local_path: Path, s3_key: str) -> str:
    import boto3

    config = Config.from_env()
    bucket = config.s3_bucket or config.aws_bucket
    if not bucket:
        raise ValueError("Set S3_BUCKET or AWS_BUCKET_NAME before uploading an artifact.")
    boto3.client("s3").upload_file(str(local_path), bucket, s3_key)
    return f"s3://{bucket}/{s3_key}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-path", default="artifacts/trend_model.joblib")
    parser.add_argument(
        "--run-id",
        required=False,
        help="Restrict training to one engineered_features run UUID.",
    )
    parser.add_argument(
        "--target",
        choices=["proxy", "editorial_label", "retail_adoption_label"],
        default="proxy",
        help="Training target. The default proxy path remains unchanged.",
    )
    parser.add_argument(
        "--outcome-dataset",
        default="files/stage4output_governed_outcome_training_dataset_20261202.csv",
        help="Governed outcome CSV used when --target is an outcome label.",
    )
    parser.add_argument("--upload-s3", action="store_true")
    parser.add_argument("--s3-key", default=None)
    args = parser.parse_args()

    artifact_path = Path(args.artifact_path)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as conn:
        if args.target == "proxy":
            features = load_engineered_features(conn, run_id=args.run_id)
        else:
            if not args.run_id:
                raise ValueError("--run-id is required for outcome-based training.")
            features = load_outcome_training_frame(
                conn,
                feature_run_id=args.run_id,
                outcome_dataset_path=args.outcome_dataset,
                target=args.target,
            )
    if features.empty:
        scope = f" for run_id {args.run_id}" if args.run_id else ""
        raise ValueError(f"No rows found in engineered_features{scope}.")

    artifact, metrics = train_artifact(features, target=args.target)
    joblib.dump(artifact, artifact_path)
    print(f"Saved model artifact: {artifact_path}")
    print(json.dumps({"model_version": artifact["artifact_version"], "target": args.target, "metrics": metrics}, indent=2))

    if args.upload_s3:
        s3_key = args.s3_key or f"models/{artifact['artifact_version']}/trend_model.joblib"
        print(f"Uploaded model artifact: {upload_to_s3(artifact_path, s3_key)}")


if __name__ == "__main__":
    main()
