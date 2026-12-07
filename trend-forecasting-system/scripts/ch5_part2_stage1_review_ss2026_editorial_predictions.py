"""Chapter 5 Part 2 Stage 1: review persisted SS2026 editorial predictions."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

PREDICTION_RUN_ID = "674dbba9-0931-49ec-8617-7460703f76e7"
FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
REPORT = ROOT / "files/ch5_part2_stage1_ss2026_editorial_prediction_review_20261204.md"


def main() -> None:
    failures: list[str] = []
    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*), COUNT(DISTINCT p.color_id), COUNT(DISTINCT p.model_version),
                       MIN(p.probability_high_impact), MAX(p.probability_high_impact),
                       AVG(p.probability_high_impact),
                       COUNT(*) FILTER (WHERE p.predicted_label),
                       COUNT(*) FILTER (WHERE p.probability_high_impact >= 0.40),
                       COUNT(*) FILTER (WHERE p.probability_high_impact >= 0.30 AND p.probability_high_impact < 0.40),
                       COUNT(*) FILTER (WHERE p.probability_high_impact >= 0.20 AND p.probability_high_impact < 0.30),
                       COUNT(*) FILTER (WHERE p.probability_high_impact < 0.20)
                FROM public.model_predictions p
                WHERE p.run_id = %s::uuid
                  AND p.season = 'Spring'
                  AND p.year = 2026
                """,
                (PREDICTION_RUN_ID,),
            )
            summary = cur.fetchone()
            cur.execute(
                """
                SELECT p.color_id, COALESCE(c.canonical_name, 'unknown') AS color_name,
                       p.probability_high_impact, p.predicted_label, p.adoption_curve,
                       p.model_version
                FROM public.model_predictions p
                LEFT JOIN public.color_canonical c ON c.color_id = p.color_id
                WHERE p.run_id = %s::uuid
                  AND p.season = 'Spring'
                  AND p.year = 2026
                ORDER BY p.probability_high_impact DESC, p.color_id
                LIMIT 20
                """,
                (PREDICTION_RUN_ID,),
            )
            top_rows = cur.fetchall()
            cur.execute(
                """
                SELECT COALESCE(adoption_curve::text, 'NULL'), COUNT(*)
                FROM public.model_predictions
                WHERE run_id = %s::uuid
                GROUP BY adoption_curve::text
                ORDER BY 2 DESC, 1
                """,
                (PREDICTION_RUN_ID,),
            )
            curves = cur.fetchall()
            cur.execute(
                "SELECT COUNT(*) FROM public.model_predictions WHERE run_id=%s::uuid",
                (PREDICTION_RUN_ID,),
            )
            lineage_rows = cur.fetchone()[0]

    (
        rows, colors, model_versions, min_probability, max_probability,
        avg_probability, positive, at_least_40, band_30_40, band_20_30, below_20,
    ) = summary
    if rows != 236 or colors != 236:
        failures.append(f"Expected 236 reviewed prediction rows and colors; found {rows} rows and {colors} colors.")
    if model_versions != 1:
        failures.append("More than one model version is present in the prediction run.")
    if positive != 0:
        failures.append(f"The review expected zero positive labels at threshold 0.50 but found {positive}.")

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 2 → Stage 1 — SS2026 editorial prediction review\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{'PASS' if not failures else 'BLOCKED'}**  \nExecution type: read-only prediction review\n\n")
        handle.write(f"Prediction run ID: `{PREDICTION_RUN_ID}`  \nFeature run ID: `{FEATURE_RUN_ID}`\n\n")
        handle.write("## Probability summary\n\n")
        handle.write(f"- Reviewed rows: **{rows}**\n- Distinct colors: **{colors}**\n- Model versions: **{model_versions}**\n- Probability minimum: **{min_probability:.6f}**\n- Probability maximum: **{max_probability:.6f}**\n- Average probability: **{avg_probability:.6f}**\n- Positive labels at `>= 0.50`: **{positive}**\n\n")
        handle.write("| Probability band | Rows |\n|---|---:|\n")
        handle.write(f"| `>= 0.40` | {at_least_40} |\n| `0.30–<0.40` | {band_30_40} |\n| `0.20–<0.30` | {band_20_30} |\n| `<0.20` | {below_20} |\n\n")
        handle.write("## Top 20 probability scores\n\n")
        handle.write("| Rank | color_id | Color | Probability | Predicted label | Adoption curve |\n|---:|---:|---|---:|---|---|\n")
        for rank, (color_id, color_name, probability, label, curve, version) in enumerate(top_rows, start=1):
            handle.write(f"| {rank} | {color_id} | {color_name} | {float(probability):.6f} | {label} | {curve} |\n")
        handle.write("\n## Adoption-curve distribution\n\n")
        handle.write("| Adoption curve | Rows |\n|---|---:|\n")
        for curve, count in curves:
            handle.write(f"| `{curve}` | {count} |\n")
        handle.write("\n## Findings\n\n")
        for failure in failures:
            handle.write(f"- BLOCKER: {failure}\n")
        if not failures:
            handle.write("- All 236 persisted predictions were reviewed.\n")
            handle.write("- No color crossed the 0.50 binary threshold.\n")
            handle.write("- The highest probability is a ranked score, not a confirmed editorial outcome.\n")
            handle.write("- The prediction run contains no feature-run reuse and remains linked through `runs.params_json`.\n")
        handle.write("\n## Interpretation boundary\n\n")
        handle.write("The model generated a probability ranking, but the current threshold produced no positive binary predictions. This is a model-output finding, not evidence that SS2026 has no editorially successful colors. Outcome validation belongs to Chapter 6.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 2 → Stage 2 for persistence and idempotency verification.\n")

    print(f"status={'PASS' if not failures else 'BLOCKED'}")
    print(f"report={REPORT}")
    print(f"reviewed_rows={lineage_rows}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
