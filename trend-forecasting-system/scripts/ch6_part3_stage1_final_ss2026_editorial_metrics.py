"""Chapter 6 Part 3 Stage 1: final SS2025-to-SS2026 editorial metrics."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/ch6_part2_stage3_ss2026_editorial_evaluation_dataset_20261205.csv"
REPORT = ROOT / "files/ch6_part3_stage1_ss2025_ss2026_editorial_out_of_time_metrics_20261205.md"


def main() -> None:
    df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)
    df = df[df["linkage_status"] == "linked"].copy()
    y_true = pd.to_numeric(df["editorial_label"], errors="coerce")
    y_probability = pd.to_numeric(df["probability_high_impact"], errors="coerce")
    y_pred = df["predicted_label"].astype(str).str.lower().eq("true").astype(int)
    valid = y_true.notna() & y_probability.notna()
    y_true = y_true[valid].astype(int)
    y_probability = y_probability[valid].astype(float)
    y_pred = y_pred[valid]
    if len(y_true) != 48 or y_true.nunique() < 2:
        raise ValueError(f"Expected 48 linked rows with both classes; found {len(y_true)} rows.")

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    metrics = {
        "F1": f1_score(y_true, y_pred, zero_division=0),
        "ROC-AUC": roc_auc_score(y_true, y_probability),
        "PR-AUC": average_precision_score(y_true, y_probability),
        "Accuracy": accuracy_score(y_true, y_pred),
        "Precision": precision_score(y_true, y_pred, zero_division=0),
        "Recall": recall_score(y_true, y_pred, zero_division=0),
        "Balanced accuracy": balanced_accuracy_score(y_true, y_pred),
        "Brier score (lower is better)": brier_score_loss(y_true, y_probability),
        "Log loss (lower is better)": log_loss(y_true, y_probability, labels=[0, 1]),
    }

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 6 → Part 3 → Stage 1 — SS2025-to-SS2026 editorial out-of-time metrics\n\n")
        handle.write("Execution date: 2026-12-05 (America/Los_Angeles)  \nStatus: **PASS WITH COVERAGE LIMITATIONS**  \nExecution type: read-only temporal evaluation\n\n")
        handle.write("## Evaluation design\n\n")
        handle.write("- Training season: **SS2025**\n- Evaluation season: **SS2026**\n- Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`\n- Prediction run: `674dbba9-0931-49ec-8617-7460703f76e7`\n- Model: `model4_rf_editorial_v1`\n- Target: `editorial_label`\n- Evaluation rows: **48**\n- Actual positives: **19**\n- Actual negatives: **29**\n\n")
        handle.write("## Confusion matrix\n\n")
        handle.write("| | Predicted 0 | Predicted 1 |\n|---|---:|---:|\n")
        handle.write(f"| Actual 0 | {tn} | {fp} |\n| Actual 1 | {fn} | {tp} |\n\n")
        handle.write("## Metrics\n\n")
        handle.write("| Metric | Value |\n|---|---:|\n")
        for name, value in metrics.items():
            handle.write(f"| {name} | {value:.6f} |\n")
        handle.write("\n## Interpretation\n\n")
        handle.write("At the configured 0.50 threshold, the model predicted every evaluated color as negative. Consequently, F1, precision, and recall are zero, while accuracy reflects the negative-class share. ROC-AUC and PR-AUC evaluate the continuous probability ranking rather than the thresholded labels.\n\n")
        handle.write("The Brier score and log loss provide probability-quality measures; they should be interpreted cautiously because the evaluation set is small and partially selected.\n\n")
        handle.write("## Coverage limitations\n\n")
        handle.write("- Metrics use 48 conflict-free linked colors, not the full 236-color SS2026 universe.\n- Sixteen NBS colors with conflicting source labels were excluded rather than assigned an arbitrary tie-break label.\n- Forty-one unresolved-NBS source rows and nine approved NBS colors absent from the SS2026 feature run were excluded.\n- No SS2026 retail metrics are available.\n- This is one temporal holdout season, not a multi-season generalization evaluation.\n\n")
        handle.write("## Decision\n\n")
        handle.write("These are the approved partial SS2025-to-SS2026 editorial out-of-time measurements. They are not production-readiness evidence. Continue to Chapter 6 → Part 3 → Stage 2 for target-specific error analysis and explicit retail-metric unavailability.\n")

    print(f"status=PASS WITH COVERAGE LIMITATIONS rows={len(y_true)}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
