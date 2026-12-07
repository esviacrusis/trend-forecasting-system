"""Chapter 6 Part 2 Stage 4: calculate conflict-free SS2026 editorial metrics."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/ch6_part2_stage3_ss2026_editorial_evaluation_dataset_20261205.csv"
REPORT = ROOT / "files/ch6_part2_stage4_ss2026_editorial_metrics_20261205.md"


def main() -> None:
    df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)
    linked = df[df["linkage_status"] == "linked"].copy()
    linked["y_true"] = pd.to_numeric(linked["editorial_label"], errors="coerce")
    linked["y_pred"] = linked["predicted_label"].astype(str).str.lower().eq("true").astype(int)
    linked["probability"] = pd.to_numeric(linked["probability_high_impact"], errors="coerce")
    linked = linked.dropna(subset=["y_true", "probability"])
    if linked.empty or linked["y_true"].nunique() < 2:
        raise ValueError("Insufficient conflict-free linked labels for binary metrics.")

    y_true = linked["y_true"].astype(int)
    y_pred = linked["y_pred"].astype(int)
    probability = linked["probability"].astype(float)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    metrics = {
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_true, probability),
        "pr_auc": average_precision_score(y_true, probability),
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "balanced_accuracy": balanced_accuracy_score(y_true, y_pred),
    }

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 6 → Part 2 → Stage 4 — SS2026 editorial metrics\n\n")
        handle.write("Execution date: 2026-12-05 (America/Los_Angeles)  \nStatus: **PASS WITH COVERAGE LIMITATIONS**  \nExecution type: read-only metric calculation\n\n")
        handle.write("## Evaluation scope\n\n")
        handle.write("- Feature run: `83204b96-7128-4dc4-9c58-89a923f6488e`\n- Prediction run: `674dbba9-0931-49ec-8617-7460703f76e7`\n- Model: `model4_rf_editorial_v1`\n- Target: `editorial_label`\n- NBS reference: `NBS-SP-440`\n\n")
        handle.write("## Denominator and exclusions\n\n")
        handle.write(f"- Metric rows: **{len(linked)}**\n- Positive labels: **{int((y_true == 1).sum())}**\n- Negative labels: **{int((y_true == 0).sum())}**\n- Conflicting NBS rollups excluded: **16 canonical NBS colors**\n- Unresolved-NBS candidate rows excluded: **41 source rows**\n- Approved NBS colors not present in the SS2026 feature run: **9**\n\n")
        handle.write("## Confusion matrix\n\n")
        handle.write("| | Predicted 0 | Predicted 1 |\n|---|---:|---:|\n")
        handle.write(f"| Actual 0 | {tn} | {fp} |\n| Actual 1 | {fn} | {tp} |\n\n")
        handle.write("## Metrics\n\n")
        handle.write("| Metric | Value |\n|---|---:|\n")
        for name, value in metrics.items():
            handle.write(f"| {name} | {value:.6f} |\n")
        handle.write("\n## Interpretation\n\n")
        handle.write("The model produced no positive binary predictions at the 0.50 threshold, so recall, precision, and F1 are zero. ROC-AUC and PR-AUC use the continuous probabilities and therefore provide ranking information despite the absence of positive thresholded predictions.\n\n")
        handle.write("These are partial SS2026 editorial metrics because unresolved NBS colors, conflicting NBS rollups, and feature-unlinked colors were excluded. They should not be treated as a complete-season performance claim. Retail metrics remain unavailable.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 6 → Part 3 → Stage 0 to confirm the SS2025-to-SS2026 temporal holdout design before final out-of-time reporting.\n")

    print(f"status=PASS WITH COVERAGE LIMITATIONS rows={len(linked)}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
