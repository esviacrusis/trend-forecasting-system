"""Chapter 4 Part 3 Stage 3 scoring-authorization gate for SS2026."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import joblib
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
FEATURE_REPORT = ROOT / "files/ch4_part3_stage2_ss2026_feature_quality_validation_20261204.md"
PREDICTOR = ROOT / "build_model_predictions.py"
EDITORIAL_ARTIFACT = ROOT / "artifacts/trend_model_editorial_ss2025_20261204.joblib"
RETAIL_ARTIFACT = ROOT / "artifacts/trend_model_retail_ss2025_20261204.joblib"
REPORT = ROOT / "files/ch4_part3_stage3_ss2026_scoring_authorization_20261204.md"


def main() -> None:
    blockers: list[str] = []
    findings: list[str] = []

    if not FEATURE_REPORT.exists():
        blockers.append("Stage 2 feature-quality report is missing.")
    else:
        stage2_text = FEATURE_REPORT.read_text(encoding="utf-8")
        if "Status: **PASS WITH COVERAGE FINDINGS**" not in stage2_text:
            blockers.append("Stage 2 did not report PASS WITH COVERAGE FINDINGS.")

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*), COUNT(DISTINCT color_id), COUNT(DISTINCT (color_id, season, year,
                    feature_window_start, feature_window_end, run_id))
                FROM public.engineered_features
                WHERE run_id = %s::uuid
                """,
                (RUN_ID,),
            )
            rows, colors, unique_grain = cur.fetchone()

    if rows != 236 or colors != 236 or unique_grain != 236:
        blockers.append("The frozen SS2026 feature run does not contain the expected 236 unique rows.")

    artifact_rows: list[dict[str, object]] = []
    expected_features = None
    for artifact_path in (EDITORIAL_ARTIFACT, RETAIL_ARTIFACT):
        if not artifact_path.exists():
            blockers.append(f"Required model artifact is missing: {artifact_path.name}")
            continue
        artifact = joblib.load(artifact_path)
        if expected_features is None:
            expected_features = artifact.get("feature_columns")
        schema_match = artifact.get("feature_columns") == expected_features
        artifact_rows.append(
            {
                "name": artifact_path.name,
                "artifact_version": artifact.get("artifact_version"),
                "target_name": artifact.get("target_name"),
                "feature_schema_match": schema_match,
                "validation": artifact.get("validation", {}).get("method"),
            }
        )
        if not schema_match:
            blockers.append(f"Model artifact feature schema differs: {artifact_path.name}")

    predictor_text = PREDICTOR.read_text(encoding="utf-8")
    loads_all_features = bool(re.search(r"features\s*=\s*load_engineered_features\(conn\)", predictor_text))
    artifact_version_guard = 'artifact.get("artifact_version") != MODEL_VERSION' in predictor_text
    if loads_all_features:
        blockers.append("build_model_predictions.py loads all engineered_features rows instead of the approved SS2026 run only.")
    if artifact_version_guard:
        blockers.append("build_model_predictions.py validates artifacts against the proxy MODEL_VERSION and cannot directly accept the editorial/retail model4 artifacts.")

    findings.append("The editorial artifact is the intended active SS2026 evaluation path.")
    findings.append("The retail artifact is provisional only because no SS2026 retail outcome dataset is available.")
    findings.append("Stage 2 coverage limitations remain: sparse Google Trends, two missing Instagram values, and 161 unknown adoption curves.")

    status = "REJECTED — scoring implementation gate" if blockers else "AUTHORIZED"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 3 → Stage 3 — SS2026 scoring authorization\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only authorization and compatibility audit\n\n")
        handle.write(f"Frozen feature run: `{RUN_ID}`\n\n")
        handle.write("## Feature-run gate\n\n")
        handle.write(f"- Rows: **{rows}**\n- Distinct colors: **{colors}**\n- Unique feature-grain rows: **{unique_grain}**\n\n")
        handle.write("## Available model artifacts\n\n")
        handle.write("| Artifact | Target | Version | Feature schema | Validation |\n|---|---|---|---|---|\n")
        for item in artifact_rows:
            handle.write(f"| `{item['name']}` | `{item['target_name']}` | `{item['artifact_version']}` | {'match' if item['feature_schema_match'] else 'mismatch'} | {item['validation']} |\n")
        handle.write("\n## Implementation findings\n\n")
        for item in blockers:
            handle.write(f"- BLOCKER: {item}\n")
        for item in findings:
            handle.write(f"- Finding: {item}\n")
        handle.write("\n## Decision\n\n")
        if blockers:
            handle.write("The SS2026 feature run itself is structurally valid, but scoring is **not authorized yet**. Chapter 5 Part 1 must first make prediction execution target the frozen run ID and select/accept the intended outcome artifact without falling back to the proxy artifact guard. No predictions were generated.\n")
        else:
            handle.write("The SS2026 feature run is authorized for scoring. Proceed to Chapter 5 Part 1.\n")
        handle.write("\n## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 1 → Stage 0 to resolve model selection and scoring compatibility before prediction generation.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if blockers:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
