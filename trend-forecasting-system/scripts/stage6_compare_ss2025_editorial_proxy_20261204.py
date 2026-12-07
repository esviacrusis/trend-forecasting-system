"""Compare editorial-target and proxy artifacts without database writes."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from model_pipeline_common import FEATURE_COLUMNS, load_engineered_features, prepare_features
from train_trend_model import get_connection


EDITORIAL_ARTIFACT = ROOT / "artifacts/trend_model_editorial_ss2025_20261204.joblib"
PROXY_ARTIFACT = ROOT / "artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib"
LABELS = ROOT / "files/stage3output_ss2025_editorial_labels_20261204.csv"
OUTPUT = ROOT / "files/stage6output_ss2025_editorial_proxy_comparison_20261204.csv"
REPORT = ROOT / "files/stage6output_ss2025_editorial_proxy_comparison_20261204.md"


def main() -> None:
    labels = pd.read_csv(LABELS, dtype=str, keep_default_na=False)
    with get_connection() as conn:
        features = load_engineered_features(conn, run_id="bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7")
    frame = prepare_features(features).merge(
        labels[["feature_id", "editorial_label"]], on="feature_id", how="inner", validate="one_to_one"
    )
    if len(frame) != 80:
        raise ValueError(f"Expected 80 comparison rows, found {len(frame)}")

    editorial_artifact = joblib.load(EDITORIAL_ARTIFACT)
    proxy_artifact = joblib.load(PROXY_ARTIFACT)
    x = frame[FEATURE_COLUMNS]
    frame["editorial_probability"] = editorial_artifact["pipeline"].predict_proba(x)[:, 1]
    frame["proxy_probability"] = proxy_artifact["pipeline"].predict_proba(x)[:, 1]
    frame["editorial_prediction"] = (frame["editorial_probability"] >= 0.5).astype(int)
    frame["proxy_prediction"] = (frame["proxy_probability"] >= 0.5).astype(int)
    frame["editorial_label"] = frame["editorial_label"].astype(int)
    frame["prediction_agreement"] = (frame["editorial_prediction"] == frame["proxy_prediction"]).astype(int)

    fields = [
        "feature_id", "color_id", "color_name", "season", "year", "editorial_label",
        "editorial_probability", "editorial_prediction", "proxy_probability",
        "proxy_prediction", "prediction_agreement",
    ]
    frame[fields].to_csv(OUTPUT, index=False)

    y = frame["editorial_label"]
    editorial_pred = frame["editorial_prediction"]
    proxy_pred = frame["proxy_prediction"]
    agreement = int(frame["prediction_agreement"].sum())
    report = f"""# Stage 6 Output — SS2025 Editorial Model vs Proxy Comparison

**Stage:** 6 — Compare supervised editorial model with proxy baseline  
**Date:** 2026-12-04  
**Status:** COMPLETE — comparison output only  
**Database writes:** None  
**Model training:** None during this stage

## Artifacts compared

| Model | Artifact | Target |
|---|---|---|
| Editorial supervised model | `artifacts/trend_model_editorial_ss2025_20261204.joblib` | `editorial_label` |
| Proxy baseline | `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib` | Composite proxy label |

## Comparison result

| Measure | Editorial model | Proxy baseline |
|---|---:|---:|
| Rows scored | {len(frame)} | {len(frame)} |
| Predicted positives at probability >= 0.5 | {int(editorial_pred.sum())} | {int(proxy_pred.sum())} |
| Reference editorial positives | {int(y.sum())} | {int(y.sum())} |
| Descriptive precision | {precision_score(y, editorial_pred, zero_division=0):.4f} | {precision_score(y, proxy_pred, zero_division=0):.4f} |
| Descriptive recall | {recall_score(y, editorial_pred, zero_division=0):.4f} | {recall_score(y, proxy_pred, zero_division=0):.4f} |
| Descriptive F1 | {f1_score(y, editorial_pred, zero_division=0):.4f} | {f1_score(y, proxy_pred, zero_division=0):.4f} |

Prediction agreement was **{agreement} of {len(frame)} rows ({agreement / len(frame):.1%})**.

## Interpretation

These metrics are descriptive only. The editorial model was trained on the same 80 rows used for this comparison, so the editorial-model metrics are in-sample and must not be interpreted as out-of-sample performance. The proxy is retained as the baseline comparison model.

The editorial model predicts the governed editorial outcome. The proxy predicts the earlier composite proxy label. They answer different questions and should not be treated as interchangeable targets.

## Limitations

- Only SS2025 is available; no time-based holdout exists.
- The editorial target contains only 5 positive rows and 75 negative rows.
- Retail training remains blocked because retail labels contain only class `1`.
- No combined editorial/retail target was created.
- Feature-leakage risk remains documented and accepted for this research run.

## Output

`{OUTPUT.relative_to(ROOT)}`

The CSV contains row-level probabilities, predictions, and agreement indicators. No database or feature-table writes were performed.
"""
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
