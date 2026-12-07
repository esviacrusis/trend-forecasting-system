"""Chapter 5 Part 1 Stage 3: authorize the corrected editorial scoring command."""

from __future__ import annotations

import sys
from pathlib import Path

import joblib
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
ARTIFACT = ROOT / "artifacts/trend_model_editorial_ss2025_20261204.joblib"
PREDICTOR = ROOT / "build_model_predictions.py"
REPORT = ROOT / "files/ch5_part1_stage3_ss2026_editorial_scoring_authorization_20261204.md"


def main() -> None:
    artifact = joblib.load(ARTIFACT)
    code = PREDICTOR.read_text(encoding="utf-8")
    failures: list[str] = []

    required_code_fragments = {
        "explicit artifact path": 'parser.add_argument("--artifact-path", required=True)',
        "explicit feature run": 'parser.add_argument("--feature-run-id", required=True)',
        "explicit season": 'parser.add_argument("--season", required=True)',
        "explicit year": 'parser.add_argument("--year", required=True, type=int)',
        "target check": 'artifact.get("target_name") != args.target',
        "run-scoped feature load": 'load_engineered_features(conn, run_id=args.feature_run_id)',
        "artifact model version": 'model_version = str(artifact["artifact_version"])',
    }
    missing = [label for label, fragment in required_code_fragments.items() if fragment not in code]
    if missing:
        failures.append(f"Prediction entry point is missing: {', '.join(missing)}.")
    if artifact.get("target_name") != "editorial_label":
        failures.append("Selected artifact does not target editorial_label.")
    if artifact.get("artifact_version") != "model4_rf_editorial_v1":
        failures.append("Selected artifact version is not model4_rf_editorial_v1.")

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM public.engineered_features WHERE run_id=%s::uuid AND season='Spring' AND year=2026",
                (FEATURE_RUN_ID,),
            )
            feature_rows = cur.fetchone()[0]
            cur.execute(
                "SELECT COUNT(*) FROM public.model_predictions WHERE run_id=%s::uuid",
                (FEATURE_RUN_ID,),
            )
            feature_run_prediction_rows = cur.fetchone()[0]

    if feature_rows != 236:
        failures.append(f"Expected 236 SS2026 feature rows for scoring, found {feature_rows}.")
    if feature_run_prediction_rows:
        failures.append("The feature run ID has been reused in model_predictions; prediction lineage is not separated.")

    status = "AUTHORIZED" if not failures else "BLOCKED"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 1 → Stage 3 — SS2026 editorial scoring authorization\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only code and lineage authorization audit\n\n")
        handle.write("## Authorized target\n\n")
        handle.write("- Target: `editorial_label`\n- Artifact: `artifacts/trend_model_editorial_ss2025_20261204.joblib`\n- Artifact version: `model4_rf_editorial_v1`\n- Feature run ID: `" + FEATURE_RUN_ID + "`\n- Scope: `Spring 2026`\n- Prediction run ID: generated separately by the prediction execution\n\n")
        handle.write("## Approved command\n\n")
        handle.write("```bash\npython build_model_predictions.py \\\n  --artifact-path artifacts/trend_model_editorial_ss2025_20261204.joblib \\\n  --feature-run-id " + FEATURE_RUN_ID + " \\\n  --season Spring \\\n  --year 2026 \\\n  --target editorial_label\n```\n\n")
        handle.write("## Checks\n\n")
        handle.write(f"- SS2026 feature rows available: **{feature_rows}**\n")
        handle.write(f"- Predictions currently written: **{feature_run_prediction_rows}**\n")
        for failure in failures:
            handle.write(f"- BLOCKER: {failure}\n")
        if not failures:
            handle.write("- The prediction entry point now scopes features to the approved run, checks the target, and uses the artifact version for model persistence.\n")
            handle.write("- No predictions were generated during this authorization stage.\n")
        handle.write("\n## Decision\n\n")
        if failures:
            handle.write("Editorial scoring is not authorized until the blockers are resolved.\n")
        else:
            handle.write("Editorial scoring is authorized for the approved SS2026 feature run. Retail scoring remains outside this authorization.\n")
        handle.write("\n## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 2 → Stage 0 to execute the authorized editorial prediction command.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
