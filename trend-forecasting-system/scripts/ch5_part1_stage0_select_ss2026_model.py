"""Chapter 5 Part 1 Stage 0: select the SS2026 scoring model."""

from __future__ import annotations

import sys
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[1]
EDITORIAL = ROOT / "artifacts/trend_model_editorial_ss2025_20261204.joblib"
RETAIL = ROOT / "artifacts/trend_model_retail_ss2025_20261204.joblib"
REPORT = ROOT / "files/ch5_part1_stage0_ss2026_model_selection_20261204.md"
FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"


def read_artifact(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(path)
    artifact = joblib.load(path)
    required = {"pipeline", "feature_columns", "artifact_version", "target_name"}
    missing = required.difference(artifact)
    if missing:
        raise ValueError(f"{path.name} is missing artifact fields: {sorted(missing)}")
    return artifact


def main() -> None:
    editorial = read_artifact(EDITORIAL)
    retail = read_artifact(RETAIL)
    failures: list[str] = []

    if editorial["target_name"] != "editorial_label":
        failures.append("The selected editorial artifact does not target editorial_label.")
    if retail["target_name"] != "retail_adoption_label":
        failures.append("The retail artifact does not target retail_adoption_label.")
    if editorial["feature_columns"] != retail["feature_columns"]:
        failures.append("Editorial and retail artifacts do not share the same feature schema.")

    status = "COMPLETE" if not failures else "BLOCKED"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 1 → Stage 0 — SS2026 model selection\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only artifact selection\n\n")
        handle.write("## Active SS2026 scoring decision\n\n")
        handle.write("- Active target: **`editorial_label`**.\n")
        handle.write("- Active model artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`.\n")
        handle.write("- SS2026 feature run to score: `" + FEATURE_RUN_ID + "`.\n")
        handle.write("- Editorial output is an SS2026 forecast subject to later editorial outcome validation.\n\n")
        handle.write("## Provisional retail decision\n\n")
        handle.write("- Retail artifact: `artifacts/trend_model_retail_ss2025_20261204.joblib`.\n")
        handle.write("- Target: `retail_adoption_label`.\n")
        handle.write("- Status: **provisional-only; not the active SS2026 scoring path** because an SS2026 retail outcome dataset is unavailable.\n\n")
        handle.write("## Artifact checks\n\n")
        handle.write(f"- Editorial artifact version: `{editorial['artifact_version']}`\n")
        handle.write(f"- Editorial target: `{editorial['target_name']}`\n")
        handle.write(f"- Editorial feature columns: **{len(editorial['feature_columns'])}**\n")
        handle.write(f"- Editorial validation method: `{editorial.get('validation', {}).get('method')}`\n")
        handle.write(f"- Retail artifact version: `{retail['artifact_version']}`\n")
        handle.write(f"- Shared feature schema: **{editorial['feature_columns'] == retail['feature_columns']}**\n\n")
        if failures:
            handle.write("## Blockers\n\n")
            for failure in failures:
                handle.write(f"- {failure}\n")
        else:
            handle.write("## Decision\n\n")
            handle.write("Stage 0 is complete. The editorial model is selected as the only active SS2026 scoring target. The retail model is retained for separate provisional analysis only. No predictions were generated and no database rows were changed.\n")
        handle.write("\n## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 1 → Stage 1 to compare the selected artifact schema with the frozen SS2026 engineered-feature schema.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
