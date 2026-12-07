"""Chapter 5 Part 3 Stage 2: explain SS2026 editorial feature importance."""

from __future__ import annotations

import sys
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model_pipeline_common import FEATURE_COLUMNS

ARTIFACT = ROOT / "artifacts/trend_model_editorial_ss2025_20261204.joblib"
REPORT = ROOT / "files/ch5_part3_stage2_ss2026_editorial_feature_importance_20261204.md"


def main() -> None:
    artifact = joblib.load(ARTIFACT)
    importance = artifact.get("feature_importance", {})
    missing = [feature for feature in FEATURE_COLUMNS if feature not in importance]
    if missing:
        raise SystemExit(f"Missing feature importance values: {missing}")

    ranked = sorted(importance.items(), key=lambda item: item[1], reverse=True)
    total = sum(float(value) for _, value in ranked)
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 3 → Stage 2 — SS2026 editorial feature-importance explanation\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \nStatus: **PASS**  \nExecution type: read-only artifact explanation\n\n")
        handle.write("## Model context\n\n")
        handle.write(f"- Artifact: `{ARTIFACT.relative_to(ROOT)}`\n- Artifact version: `{artifact.get('artifact_version')}`\n- Target: `{artifact.get('target_name')}`\n- Feature run scored: `83204b96-7128-4dc4-9c58-89a923f6488e`\n- Importance source: Random Forest artifact feature importances\n\n")
        handle.write("## Ranked feature importance\n\n")
        handle.write("| Rank | Feature | Relative importance | Share of reported importance |\n|---:|---|---:|---:|\n")
        for rank, (feature, value) in enumerate(ranked, 1):
            value = float(value)
            share = value / total if total else 0.0
            handle.write(f"| {rank} | `{feature}` | {value:.6f} | {share:.1%} |\n")
        handle.write("\n## Interpretation\n\n")
        handle.write("These values describe how the fitted Random Forest divided feature-split importance during training. They are not causal effects, coefficients, or guarantees that increasing a feature will increase editorial probability.\n\n")
        handle.write("The importance values come from the SS2025-trained artifact and explain model behavior when scoring SS2026. They do not measure SS2026 ground-truth relevance until Chapter 6 validation is performed.\n\n")
        handle.write("## Coverage caveats\n\n")
        handle.write("- Google Trends is populated for only 12 of 236 SS2026 feature rows, so its importance should be interpreted cautiously.\n- Editorial feature fields are NULL by design because editorial evidence is the outcome target, not an input.\n- `search_peak` is zero-filled because `google_trends_peak_index` is absent from the SS2026 `features_json` payload.\n- The model was trained on one season and has no time-based holdout metrics.\n\n")
        handle.write("## Decision\n\n")
        handle.write("Feature importance is documented as a descriptive explanation appendix. It does not change predictions, labels, model thresholds, or feature rows.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 3 → Stage 3 to release the SS2026 forecast as provisional pending Chapter 6 editorial validation.\n")

    print("status=PASS")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
