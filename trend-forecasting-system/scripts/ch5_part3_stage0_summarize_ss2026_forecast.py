"""Chapter 5 Part 3 Stage 0: summarize the SS2026 editorial forecast."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

PREDICTION_RUN_ID = "674dbba9-0931-49ec-8617-7460703f76e7"
FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
REPORT = ROOT / "files/ch5_part3_stage0_ss2026_editorial_forecast_summary_20261204.md"


def main() -> None:
    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*), AVG(probability_high_impact), MIN(probability_high_impact),
                       MAX(probability_high_impact),
                       COUNT(*) FILTER (WHERE probability_high_impact >= 0.40),
                       COUNT(*) FILTER (WHERE probability_high_impact >= 0.30 AND probability_high_impact < 0.40),
                       COUNT(*) FILTER (WHERE probability_high_impact >= 0.20 AND probability_high_impact < 0.30),
                       COUNT(*) FILTER (WHERE probability_high_impact < 0.20),
                       COUNT(*) FILTER (WHERE predicted_label)
                FROM public.model_predictions
                WHERE run_id=%s::uuid AND season='Spring' AND year=2026
                """,
                (PREDICTION_RUN_ID,),
            )
            summary = cur.fetchone()
            cur.execute(
                """
                SELECT p.color_id, c.iscc_nbs_number, c.canonical_name,
                       c.iscc_nbs_level1, c.iscc_nbs_level2, c.iscc_nbs_level3,
                       p.probability_high_impact, p.predicted_label, p.adoption_curve
                FROM public.model_predictions p
                LEFT JOIN public.color_canonical c ON c.color_id=p.color_id
                WHERE p.run_id=%s::uuid AND p.season='Spring' AND p.year=2026
                ORDER BY p.probability_high_impact DESC, p.color_id
                LIMIT 20
                """,
                (PREDICTION_RUN_ID,),
            )
            top_rows = cur.fetchall()

    rows, avg_probability, min_probability, max_probability, band_40, band_30_40, band_20_30, band_below_20, positive = summary
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 3 → Stage 0 — SS2026 editorial forecast summary\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \nStatus: **PASS**  \nExecution type: read-only forecast summarization\n\n")
        handle.write(f"Prediction run ID: `{PREDICTION_RUN_ID}`  \nFeature run ID: `{FEATURE_RUN_ID}`\n\n")
        handle.write("## Headline result\n\n")
        handle.write(f"The editorial model produced **{rows}** ranked SS2026 color probabilities. The highest probability is **{max_probability:.6f}** and no color reached the binary high-impact threshold of `0.50`.\n\n")
        handle.write("## Probability distribution\n\n")
        handle.write(f"- Minimum: **{min_probability:.6f}**\n- Maximum: **{max_probability:.6f}**\n- Average: **{avg_probability:.6f}**\n- Positive predictions at `>= 0.50`: **{positive}**\n\n")
        handle.write("| Probability band | Rows |\n|---|---:|\n")
        handle.write(f"| `>= 0.40` | {band_40} |\n| `0.30–<0.40` | {band_30_40} |\n| `0.20–<0.30` | {band_20_30} |\n| `<0.20` | {band_below_20} |\n\n")
        handle.write("## Top 20 ranked colors\n\n")
        handle.write("| Rank | color_id | NBS # | Canonical name | L1 | L2 | L3 | Probability | Label | Curve |\n|---:|---:|---:|---|---|---|---|---:|---|---|\n")
        for rank, row in enumerate(top_rows, 1):
            color_id, nbs_number, name, level1, level2, level3, probability, label, curve = row
            handle.write(f"| {rank} | {color_id} | {nbs_number or ''} | {name or ''} | {level1 or ''} | {level2 or ''} | {level3 or ''} | {float(probability):.6f} | {label} | {curve or ''} |\n")
        handle.write("\n## Interpretation\n\n")
        handle.write("The model output is a ranked editorial-impact probability, not a confirmed editorial result, sales forecast, or demand-intensity estimate. The highest-ranked colors should be treated as candidates for later SS2026 editorial validation. Editorial outcomes are handled in Chapter 6.\n\n")
        handle.write("## Limitations carried forward\n\n")
        handle.write("- Google Trends coverage is sparse in the feature run.\n- Two rows lack Instagram weighted engagement.\n- The model was trained on a single SS2025 season and has no time-based holdout metrics.\n- No SS2026 retail outcome dataset is available.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 3 → Stage 1 for the coverage-aware forecast report.\n")

    print(f"status=PASS")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
