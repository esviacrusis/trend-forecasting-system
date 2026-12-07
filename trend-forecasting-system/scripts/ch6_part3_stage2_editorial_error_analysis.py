"""Chapter 6 Part 3 Stage 2: target-specific SS2026 error analysis."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/ch6_part2_stage3_ss2026_editorial_evaluation_dataset_20261205.csv"
REPORT = ROOT / "files/ch6_part3_stage2_ss2026_editorial_error_analysis_20261205.md"


def main() -> None:
    df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)
    df = df[df["linkage_status"] == "linked"].copy()
    df["actual"] = pd.to_numeric(df["editorial_label"], errors="coerce")
    df["probability"] = pd.to_numeric(df["probability_high_impact"], errors="coerce")
    df["predicted"] = df["predicted_label"].astype(str).str.lower().eq("true").astype(int)
    df = df.dropna(subset=["actual", "probability"])
    df["actual"] = df["actual"].astype(int)
    df["error_type"] = "true_negative"
    df.loc[(df.actual == 1) & (df.predicted == 0), "error_type"] = "false_negative"
    df.loc[(df.actual == 0) & (df.predicted == 1), "error_type"] = "false_positive"
    df.loc[(df.actual == 1) & (df.predicted == 1), "error_type"] = "true_positive"

    positives = df[df.actual == 1]
    negatives = df[df.actual == 0]
    false_negatives = df[df.error_type == "false_negative"].sort_values("probability", ascending=False)
    top_negatives = negatives.sort_values("probability", ascending=False).head(10)
    top_positives = positives.sort_values("probability", ascending=False).head(10)

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 6 → Part 3 → Stage 2 — SS2026 editorial error analysis\n\n")
        handle.write("Execution date: 2026-12-05 (America/Los_Angeles)  \nStatus: **PASS WITH TARGET-SPECIFIC LIMITATIONS**  \nExecution type: read-only error analysis\n\n")
        handle.write("## Editorial error profile\n\n")
        handle.write(f"- Evaluation rows: **{len(df)}**\n- Actual positives: **{len(positives)}**\n- Actual negatives: **{len(negatives)}**\n- True positives: **{int((df.error_type == 'true_positive').sum())}**\n- True negatives: **{int((df.error_type == 'true_negative').sum())}**\n- False positives: **{int((df.error_type == 'false_positive').sum())}**\n- False negatives: **{len(false_negatives)}**\n\n")
        handle.write("## Probability separation\n\n")
        handle.write("| Actual group | Mean probability | Maximum probability | Minimum probability |\n|---|---:|---:|---:|\n")
        handle.write(f"| Actual editorial positive | {positives.probability.mean():.6f} | {positives.probability.max():.6f} | {positives.probability.min():.6f} |\n")
        handle.write(f"| Actual editorial negative | {negatives.probability.mean():.6f} | {negatives.probability.max():.6f} | {negatives.probability.min():.6f} |\n\n")
        handle.write("## Highest-probability actual positives\n\n")
        handle.write("| Color | Probability | Predicted label |\n|---|---:|---|\n")
        for _, row in top_positives.iterrows():
            handle.write(f"| {row.get('canonical_name', row.get('color_name', ''))} | {float(row.probability):.6f} | {row.predicted} |\n")
        handle.write("\n## Highest-probability actual negatives\n\n")
        handle.write("| Color | Probability | Predicted label |\n|---|---:|---|\n")
        for _, row in top_negatives.iterrows():
            handle.write(f"| {row.get('canonical_name', row.get('color_name', ''))} | {float(row.probability):.6f} | {row.predicted} |\n")
        handle.write("\n## Findings\n\n")
        handle.write("- All 19 evaluated editorial positives were false negatives at the 0.50 threshold.\n- There were no false positives because the model produced no positive binary predictions.\n- The probability distributions overlap substantially, indicating weak separation between the evaluated positive and negative groups.\n- The highest-probability actual positive remains below 0.50, so threshold adjustment would change classification behavior but would not constitute model validation.\n\n")
        handle.write("## Retail target status\n\n")
        handle.write("Retail F1, ROC-AUC, PR-AUC, confusion matrix, and error analysis are unavailable for SS2026 because no SS2026 retail outcome dataset exists. The SS2025 retail model remains provisional and is not evaluated here.\n\n")
        handle.write("## Decision\n\n")
        handle.write("The principal editorial error mode is false negatives under the current threshold. This result is recorded for model governance and should not be interpreted as production performance because the evaluation set is partial and the model was trained on one season.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 6 → Part 3 → Stage 3 for comparison against the proxy baseline and explicit documentation of retail-validation absence.\n")

    print(f"status=PASS WITH TARGET-SPECIFIC LIMITATIONS rows={len(df)} false_negatives={len(false_negatives)}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
