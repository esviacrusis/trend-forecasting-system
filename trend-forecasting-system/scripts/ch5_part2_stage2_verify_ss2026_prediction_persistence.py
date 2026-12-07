"""Chapter 5 Part 2 Stage 2: verify SS2026 prediction persistence."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

PREDICTION_RUN_ID = "674dbba9-0931-49ec-8617-7460703f76e7"
FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
REPORT = ROOT / "files/ch5_part2_stage2_ss2026_prediction_persistence_20261204.md"


def main() -> None:
    failures: list[str] = []
    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*), COUNT(DISTINCT color_id),
                       COUNT(DISTINCT (color_id, season, year, model_version, run_id)),
                       COUNT(*) FILTER (WHERE run_id IS NULL),
                       COUNT(*) FILTER (WHERE model_version <> 'model4_rf_editorial_v1'),
                       COUNT(*) FILTER (WHERE season <> 'Spring' OR year <> 2026),
                       COUNT(*) FILTER (WHERE probability_high_impact IS NULL),
                       COUNT(*) FILTER (WHERE predicted_label IS NULL)
                FROM public.model_predictions
                WHERE run_id = %s::uuid
                """,
                (PREDICTION_RUN_ID,),
            )
            prediction = cur.fetchone()
            cur.execute(
                """
                SELECT run_id, pipeline_name, finished_at, params_json->>'target_name',
                       params_json->>'feature_run_id', params_json->>'model_version',
                       (params_json->'prediction_summary'->>'row_count')::int
                FROM public.runs
                WHERE run_id = %s::uuid
                """,
                (PREDICTION_RUN_ID,),
            )
            run = cur.fetchone()
            cur.execute(
                """
                SELECT mp.model_id, m.name, m.task, m.version, COUNT(*)
                FROM public.model_predictions mp
                LEFT JOIN public.models m ON m.model_id = mp.model_id
                WHERE mp.run_id = %s::uuid
                GROUP BY mp.model_id, m.name, m.task, m.version
                """,
                (PREDICTION_RUN_ID,),
            )
            models = cur.fetchall()
            cur.execute(
                """
                SELECT COUNT(*)
                FROM public.model_predictions
                WHERE run_id = %s::uuid
                  AND model_version = 'model4_rf_editorial_v1'
                  AND season = 'Spring' AND year = 2026
                """,
                (PREDICTION_RUN_ID,),
            )
            scoped_rows = cur.fetchone()[0]

    (
        rows, colors, unique_grain, null_run, wrong_version,
        wrong_scope, null_probability, null_label,
    ) = prediction
    if rows != 236 or colors != 236:
        failures.append(f"Expected 236 persisted rows and colors; found {rows} rows and {colors} colors.")
    if unique_grain != rows:
        failures.append("Prediction unique-key grain contains duplicates.")
    if null_run or wrong_version or wrong_scope or null_probability or null_label:
        failures.append("Prediction lineage, scope, or required-value integrity failed.")
    if not run or run[1] != "model_predict" or run[2] is None:
        failures.append("Prediction run is missing, has the wrong pipeline name, or is not closed.")
    if run and run[4] != FEATURE_RUN_ID:
        failures.append("Prediction run does not reference the approved feature run.")
    if scoped_rows != rows:
        failures.append("Not all persisted rows match the approved editorial scope/version.")

    status = "PASS" if not failures else "BLOCKED"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 2 → Stage 2 — SS2026 prediction persistence verification\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only persistence and idempotency audit\n\n")
        handle.write(f"Prediction run ID: `{PREDICTION_RUN_ID}`  \nFeature run ID: `{FEATURE_RUN_ID}`\n\n")
        handle.write("## Persistence checks\n\n")
        handle.write(f"- Persisted rows: **{rows}**\n- Distinct colors: **{colors}**\n- Unique prediction-grain rows: **{unique_grain}**\n- NULL run IDs: **{null_run}**\n- Wrong model-version rows: **{wrong_version}**\n- Wrong-scope rows: **{wrong_scope}**\n- NULL probabilities: **{null_probability}**\n- NULL predicted labels: **{null_label}**\n- Correctly scoped editorial rows: **{scoped_rows}**\n\n")
        handle.write("## Run metadata\n\n")
        if run:
            handle.write(f"- Pipeline: `{run[1]}`\n- Finished: **{run[2] is not None}**\n- Target: `{run[3]}`\n- Feature run recorded: `{run[4]}`\n- Model version recorded: `{run[5]}`\n- Summary row count: **{run[6]}**\n")
        else:
            handle.write("- Prediction run record not found.\n")
        handle.write("\n## Model linkage\n\n")
        handle.write("| model_id | name | task | version | rows |\n|---:|---|---|---|---:|\n")
        for model_id, name, task, version, count in models:
            handle.write(f"| {model_id} | `{name}` | `{task}` | `{version}` | {count} |\n")
        handle.write("\n## Findings and decision\n\n")
        for failure in failures:
            handle.write(f"- BLOCKER: {failure}\n")
        if not failures:
            handle.write("- All 236 editorial predictions are persisted under one closed prediction run.\n")
            handle.write("- The prediction grain is unique, and the approved feature run is recorded in run metadata.\n")
            handle.write("- No rerun or duplicate insertion was performed during this stage.\n")
            handle.write("- Persistence is ready for Chapter 5 Part 3 reporting.\n")
        handle.write("\n## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 3 → Stage 0 for the SS2026 forecast summary.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
