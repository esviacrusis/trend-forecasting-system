"""Chapter 5 Part 1 Stage 2: freeze SS2026 editorial prediction lineage."""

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
REPORT = ROOT / "files/ch5_part1_stage2_ss2026_editorial_prediction_lineage_20261204.md"


def main() -> None:
    artifact = joblib.load(ARTIFACT)
    failures: list[str] = []

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*), COUNT(DISTINCT c.nbs_reference_version),
                       MIN(c.nbs_reference_version), COUNT(DISTINCT c.nbs_mapping_version),
                       MIN(c.nbs_mapping_version)
                FROM public.engineered_features e
                JOIN public.color_canonical c ON c.color_id = e.color_id
                WHERE e.run_id = %s::uuid
                """,
                (FEATURE_RUN_ID,),
            )
            feature_rows, nbs_ref_count, nbs_reference, nbs_mapping_count, nbs_mapping = cur.fetchone()
            cur.execute(
                "SELECT COUNT(*) FROM public.model_predictions WHERE run_id = %s::uuid",
                (FEATURE_RUN_ID,),
            )
            predictions_on_feature_run = cur.fetchone()[0]

    if feature_rows != 236:
        failures.append(f"Expected 236 SS2026 feature rows, found {feature_rows}.")
    if nbs_ref_count != 1 or nbs_reference != "NBS-SP-440":
        failures.append("The feature run does not have one approved NBS reference version.")
    if nbs_mapping_count != 1:
        failures.append("The feature run has inconsistent NBS mapping versions.")
    if artifact.get("target_name") != "editorial_label":
        failures.append("The selected artifact target is not editorial_label.")
    if predictions_on_feature_run:
        failures.append("Prediction records were already written using the feature run ID as prediction run ID.")

    status = "COMPLETE WITH LINEAGE IMPLEMENTATION NOTE" if not failures else "BLOCKED"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 1 → Stage 2 — SS2026 editorial prediction lineage\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only lineage freeze and database audit\n\n")
        handle.write("## Frozen editorial lineage\n\n")
        handle.write("| Lineage item | Approved value |\n|---|---|\n")
        handle.write(f"| Target | `editorial_label` |\n| Model artifact | `{ARTIFACT.relative_to(ROOT)}` |\n| Model version | `{artifact.get('artifact_version')}` |\n| Outcome policy | `{artifact.get('outcome_policy_version')}` |\n| Feature run ID | `{FEATURE_RUN_ID}` |\n| Feature scope | `Spring 2026` |\n| Feature window | `2025-08-01` through `2025-11-30` |\n| NBS reference | `{nbs_reference}` |\n| NBS mapping version | `{nbs_mapping}` |\n| Prediction run ID | `Not assigned until prediction execution` |\n\n")
        handle.write("## Retail boundary\n\n")
        handle.write("- The retail artifact remains provisional-only and is not part of the active SS2026 scoring lineage.\n")
        handle.write("- No SS2026 retail outcome dataset is available for validation.\n\n")
        handle.write("## Findings\n\n")
        for failure in failures:
            handle.write(f"- BLOCKER: {failure}\n")
        if not failures:
            handle.write("- The feature run contains 236 rows under one NBS reference and one mapping version.\n")
            handle.write("- No predictions have been written under the feature run ID. A prediction run must receive its own UUID and must not reuse the feature run ID.\n")
            handle.write("- The current predictor still needs explicit artifact and feature-run parameters before execution can preserve this lineage.\n")
        handle.write("\n## Decision\n\n")
        if failures:
            handle.write("Lineage is not frozen for scoring because the listed blockers remain.\n")
        else:
            handle.write("Stage 2 is complete. The editorial model, feature run, NBS reference, and target policy are frozen. The prediction run UUID will be generated at execution and recorded separately.\n")
        handle.write("\n## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 1 → Stage 3 to approve the corrected editorial scoring command and target scope.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
