"""Chapter 6 Part 3 Stage 3: compare editorial model with the proxy baseline."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import psycopg2
from sklearn.metrics import accuracy_score, average_precision_score, balanced_accuracy_score, f1_score, precision_score, recall_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config
from model_pipeline_common import load_engineered_features, prepare_features
from train_trend_model import build_proxy_score

EVALUATION = ROOT / "files/ch6_part2_stage3_ss2026_editorial_evaluation_dataset_20261205.csv"
REPORT = ROOT / "files/ch6_part3_stage3_ss2026_editorial_proxy_comparison_20261205.md"
FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"


def metric_row(y_true, scores, labels):
    return {
        "F1": f1_score(y_true, labels, zero_division=0),
        "ROC-AUC": roc_auc_score(y_true, scores),
        "PR-AUC": average_precision_score(y_true, scores),
        "Accuracy": accuracy_score(y_true, labels),
        "Precision": precision_score(y_true, labels, zero_division=0),
        "Recall": recall_score(y_true, labels, zero_division=0),
        "Balanced accuracy": balanced_accuracy_score(y_true, labels),
    }


def main() -> None:
    evaluation = pd.read_csv(EVALUATION, dtype=str, keep_default_na=False)
    evaluation = evaluation[evaluation["linkage_status"] == "linked"].copy()
    evaluation["canonical_color_id"] = pd.to_numeric(evaluation["canonical_color_id"], errors="coerce").astype(int)
    evaluation["actual"] = pd.to_numeric(evaluation["editorial_label"], errors="coerce")
    evaluation["editorial_probability"] = pd.to_numeric(evaluation["probability_high_impact"], errors="coerce")
    evaluation["editorial_label_predicted"] = evaluation["predicted_label"].astype(str).str.lower().eq("true").astype(int)

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        features = prepare_features(load_engineered_features(conn, run_id=FEATURE_RUN_ID))
    features["proxy_score"] = build_proxy_score(features)
    proxy_threshold = float(features["proxy_score"].quantile(0.70))
    features["proxy_label"] = (features["proxy_score"] >= proxy_threshold).astype(int)
    proxy = features[["color_id", "proxy_score", "proxy_label"]].rename(columns={"color_id": "canonical_color_id"})
    joined = evaluation.merge(proxy, on="canonical_color_id", how="inner", validate="one_to_one")
    if len(joined) != 48:
        raise ValueError(f"Expected 48 linked evaluation rows, found {len(joined)}")

    y_true = joined["actual"].astype(int)
    editorial_metrics = metric_row(y_true, joined["editorial_probability"].astype(float), joined["editorial_label_predicted"].astype(int))
    proxy_metrics = metric_row(y_true, joined["proxy_score"].astype(float), joined["proxy_label"].astype(int))

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 6 → Part 3 → Stage 3 — SS2026 editorial model versus proxy\n\n")
        handle.write("Execution date: 2026-12-05 (America/Los_Angeles)  \nStatus: **PASS WITH COMPARISON LIMITATIONS**  \nExecution type: read-only comparative evaluation\n\n")
        handle.write(f"Feature run: `{FEATURE_RUN_ID}`  \nEvaluation rows: **{len(joined)}**  \nActual positives: **{int((y_true == 1).sum())}**  \nActual negatives: **{int((y_true == 0).sum())}**\n\n")
        handle.write("## Comparison\n\n")
        handle.write("| Metric | Editorial model | Proxy baseline |\n|---|---:|---:|\n")
        for metric in editorial_metrics:
            handle.write(f"| {metric} | {editorial_metrics[metric]:.6f} | {proxy_metrics[metric]:.6f} |\n")
        handle.write("\n## Proxy configuration\n\n")
        handle.write(f"- Proxy score: existing composite proxy implementation in `train_trend_model.py`.\n- Proxy threshold: top 30% of the SS2026 feature-run proxy score distribution (`{proxy_threshold:.6f}`).\n- Proxy positive labels in the full 236-row feature run: **{int(features['proxy_label'].sum())}**.\n- Proxy positive labels in the 48-row evaluation set: **{int(joined['proxy_label'].sum())}**.\n\n")
        handle.write("## Findings\n\n")
        handle.write("- The editorial model and proxy are compared on the same 48 conflict-free linked colors.\n- The proxy is a descriptive baseline, not the approved target model.\n- Neither comparison is a complete SS2026 evaluation because unresolved NBS colors, conflicting NBS rollups, and unlinked colors are excluded.\n- Retail model comparison and retail metrics are unavailable because there is no SS2026 retail outcome dataset.\n\n")
        handle.write("## Decision\n\n")
        handle.write("The comparative result is recorded for governance and interpretation. It does not authorize threshold changes, retraining, or production deployment.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 6 → Part 3 → Stage 4 for evaluation-report sign-off.\n")

    print(f"status=PASS WITH COMPARISON LIMITATIONS rows={len(joined)}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
