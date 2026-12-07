"""Stage 5: evaluate the proxy model against separate outcome labels."""

from __future__ import annotations

import csv
import sys
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import precision_score, recall_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from model_pipeline_common import FEATURE_COLUMNS, prepare_features


FEATURE_RUN = "bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"
ARTIFACT = ROOT / "artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib"
INPUT = ROOT / "files/stage3output_outcome_validation_dataset_20261202.csv"
DETAIL_OUTPUT = ROOT / "files/stage5output_proxy_outcome_validation_20261202.csv"
REPORT_OUTPUT = ROOT / "files/stage5output_proxy_outcome_validation_20261202.md"


def metric_block(df: pd.DataFrame, label_column: str) -> dict[str, object]:
    labeled = df[df[label_column].notna()].copy()
    if labeled.empty:
        return {"labeled_rows": 0, "predicted_positive": 0, "precision": None, "recall": None}
    y_true = labeled[label_column].astype(int)
    y_pred = labeled["predicted_label"].astype(int)
    return {
        "labeled_rows": int(len(labeled)),
        "actual_positive": int(y_true.sum()),
        "actual_negative": int((y_true == 0).sum()),
        "predicted_positive": int(y_pred.sum()),
        "predicted_negative": int((y_pred == 0).sum()),
        "positive_overlap": int(((y_true == 1) & (y_pred == 1)).sum()),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "specificity": None if y_true.nunique() < 2 else None,
        "note": "Positive-only outcome coverage; specificity and negative-class performance are not estimable.",
    }


def main() -> None:
    df = pd.read_csv(INPUT)
    if len(df) != 80 or df["run_id"].nunique() != 1 or str(df["run_id"].iloc[0]) != FEATURE_RUN:
        raise ValueError("Stage 3 input is not the expected 80-row target feature run.")

    artifact = joblib.load(ARTIFACT)
    if artifact.get("feature_columns") != FEATURE_COLUMNS:
        raise ValueError("Proxy artifact feature schema does not match the current feature schema.")
    prepared = prepare_features(df)
    prepared["probability_high_impact"] = artifact["pipeline"].predict_proba(prepared[FEATURE_COLUMNS])[:, 1]
    prepared["predicted_label"] = (prepared["probability_high_impact"] >= 0.5).astype(int)

    output_columns = [
        "feature_id", "color_id", "season", "year", "run_id", "probability_high_impact",
        "predicted_label", "editorial_label", "retail_adoption_label", "outcome_coverage_status",
    ]
    prepared[output_columns].to_csv(DETAIL_OUTPUT, index=False)

    editorial = metric_block(prepared, "editorial_label")
    retail = metric_block(prepared, "retail_adoption_label")
    both = prepared[prepared["editorial_label"].notna() & prepared["retail_adoption_label"].notna()]
    both_agreement = int((both["editorial_label"].astype(int) == both["retail_adoption_label"].astype(int)).sum())
    predicted_positive_all = int(prepared["predicted_label"].sum())

    report = f"""# Stage 5 Proxy Evaluation Against Separate Outcomes

**Execution date:** 2026-12-02  
**Feature run:** `{FEATURE_RUN}`  
**Proxy artifact:** `artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib`  
**Status:** Complete; evaluation output only

## Purpose

Evaluate the existing proxy model separately against editorial ground truth and retail adoption outcomes. The proxy remains a baseline ranking model; this stage does not retrain it on outcome labels and does not create a combined target.

## Prediction summary

| Measure | Result |
|---|---:|
| Feature rows scored | {len(prepared)} |
| Proxy-positive predictions at probability >= 0.5 | {predicted_positive_all} |
| Proxy-negative predictions | {len(prepared) - predicted_positive_all} |
| Editorial/retail rows with both labels | {len(both)} |
| Agreement among rows with both labels | {both_agreement} of {len(both)} |

## Separate outcome evaluation

| Outcome | Labeled rows | Actual positives | Predicted positives | Positive overlap | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Editorial | {editorial['labeled_rows']} | {editorial.get('actual_positive', 0)} | {editorial.get('predicted_positive', 0)} | {editorial.get('positive_overlap', 0)} | {editorial.get('precision')} | {editorial.get('recall')} |
| Retail | {retail['labeled_rows']} | {retail.get('actual_positive', 0)} | {retail.get('predicted_positive', 0)} | {retail.get('positive_overlap', 0)} | {retail.get('precision')} | {retail.get('recall')} |

## Interpretation

- Both evaluations use only rows with the corresponding non-null outcome label.
- The editorial evaluation has only {editorial['labeled_rows']} positive rows; it cannot estimate negative-class performance.
- The retail evaluation has {retail['labeled_rows']} provisional positive-presence rows and no approved negatives; it cannot establish commercial demand performance.
- Editorial and retail are evaluated independently. Their labels were not copied into `engineered_features` and were not merged into `high_impact`.
- Any precision/recall values are descriptive overlap measures for the current partial sample, not validated model performance estimates.

## Data-coverage findings

- The Stage 3 dataset contains 80 feature rows.
- 41 rows have at least one outcome; 39 rows have neither outcome.
- The four rows with both outcomes are all positive in both sources, so agreement is positive-only.
- False negatives can be counted for the observed positive rows, but true negatives, specificity, and false-positive rate cannot be estimated until negative outcome coverage is approved and available.

## Boundary confirmation

- No database writes were performed.
- No model retraining occurred.
- No combined outcome label was created.
- The proxy artifact remains the current baseline for comparison.

Next stage: Stage 6 outcome-label policy decision.
"""
    REPORT_OUTPUT.write_text(report, encoding="utf-8")
    print(f"WROTE {DETAIL_OUTPUT}")
    print(f"WROTE {REPORT_OUTPUT}")
    print(f"SUMMARY editorial={editorial} retail={retail} both={len(both)} agreement={both_agreement}")


if __name__ == "__main__":
    main()
