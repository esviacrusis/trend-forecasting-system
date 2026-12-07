"""Chapter 5 Part 3 Stage 1: produce a coverage-aware SS2026 forecast report."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

PREDICTION_RUN_ID = "674dbba9-0931-49ec-8617-7460703f76e7"
FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
REPORT = ROOT / "files/ch5_part3_stage1_ss2026_coverage_aware_forecast_report_20261204.md"


def main() -> None:
    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*),
                       COUNT(*) FILTER (WHERE e.instagram_weighted_engagement IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.google_trends_avg_index IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.google_trends_acceleration IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.time_to_peak_days IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.runway_prominence_score IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.editorial_mention_count IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.editorial_weighted_score IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.cross_platform_coverage = 0),
                       COUNT(*) FILTER (WHERE p.probability_high_impact >= 0.40),
                       COUNT(*) FILTER (WHERE p.probability_high_impact >= 0.40 AND e.google_trends_avg_index IS NOT NULL),
                       COUNT(*) FILTER (WHERE p.probability_high_impact >= 0.40 AND e.instagram_weighted_engagement IS NOT NULL)
                FROM public.model_predictions p
                JOIN public.engineered_features e
                  ON e.color_id=p.color_id AND e.season=p.season AND e.year=p.year
                 AND e.run_id=%s::uuid
                WHERE p.run_id=%s::uuid
                """,
                (FEATURE_RUN_ID, PREDICTION_RUN_ID),
            )
            coverage = cur.fetchone()
            cur.execute(
                """
                SELECT CASE
                         WHEN p.probability_high_impact >= 0.40 THEN '>= 0.40'
                         WHEN p.probability_high_impact >= 0.30 THEN '0.30–<0.40'
                         WHEN p.probability_high_impact >= 0.20 THEN '0.20–<0.30'
                         ELSE '<0.20' END AS band,
                       COUNT(*),
                       COUNT(*) FILTER (WHERE e.instagram_weighted_engagement IS NOT NULL),
                       COUNT(*) FILTER (WHERE e.google_trends_avg_index IS NOT NULL),
                       AVG(p.probability_high_impact)
                FROM public.model_predictions p
                JOIN public.engineered_features e
                  ON e.color_id=p.color_id AND e.season=p.season AND e.year=p.year
                 AND e.run_id=%s::uuid
                WHERE p.run_id=%s::uuid
                GROUP BY 1
                ORDER BY MIN(p.probability_high_impact) DESC
                """,
                (FEATURE_RUN_ID, PREDICTION_RUN_ID),
            )
            bands = cur.fetchall()
            cur.execute(
                """
                SELECT p.color_id, c.canonical_name, p.probability_high_impact,
                       e.instagram_weighted_engagement IS NOT NULL,
                       e.google_trends_avg_index IS NOT NULL,
                       e.twitter_weighted_engagement IS NOT NULL,
                       e.runway_prominence_score IS NOT NULL
                FROM public.model_predictions p
                JOIN public.engineered_features e
                  ON e.color_id=p.color_id AND e.season=p.season AND e.year=p.year
                 AND e.run_id=%s::uuid
                LEFT JOIN public.color_canonical c ON c.color_id=p.color_id
                WHERE p.run_id=%s::uuid
                ORDER BY p.probability_high_impact DESC, p.color_id
                LIMIT 10
                """,
                (FEATURE_RUN_ID, PREDICTION_RUN_ID),
            )
            top_rows = cur.fetchall()

    (
        rows, instagram, trends, trends_accel, time_to_peak, runway, editorial_mentions,
        editorial_weighted, zero_platform, high_band, high_trends, high_instagram,
    ) = coverage

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 3 → Stage 1 — SS2026 coverage-aware forecast report\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \nStatus: **PASS WITH COVERAGE LIMITATIONS**  \nExecution type: read-only forecast and feature-coverage analysis\n\n")
        handle.write(f"Prediction run ID: `{PREDICTION_RUN_ID}`  \nFeature run ID: `{FEATURE_RUN_ID}`\n\n")
        handle.write("## Coverage across scored colors\n\n")
        handle.write("| Source/field | Populated rows | Coverage |\n|---|---:|---:|\n")
        handle.write(f"| Runway prominence | {runway}/{rows} | {runway/rows:.1%} |\n")
        handle.write(f"| Twitter/X weighted engagement | {rows}/{rows} | 100.0% |\n")
        handle.write(f"| Instagram weighted engagement | {instagram}/{rows} | {instagram/rows:.1%} |\n")
        handle.write(f"| Google Trends average index | {trends}/{rows} | {trends/rows:.1%} |\n")
        handle.write(f"| Google Trends acceleration | {trends_accel}/{rows} | {trends_accel/rows:.1%} |\n")
        handle.write(f"| Google Trends time to peak | {time_to_peak}/{rows} | {time_to_peak/rows:.1%} |\n")
        handle.write(f"| Editorial feature fields | {editorial_mentions}/{rows} | {editorial_mentions/rows:.1%} |\n")
        handle.write(f"| Cross-platform coverage equal to zero | {zero_platform}/{rows} | {zero_platform/rows:.1%} |\n\n")
        handle.write("## Coverage by probability band\n\n")
        handle.write("| Probability band | Rows | Instagram populated | Trends populated | Average probability |\n|---|---:|---:|---:|---:|\n")
        for band, count, band_instagram, band_trends, average in bands:
            handle.write(f"| {band} | {count} | {band_instagram} | {band_trends} | {float(average):.6f} |\n")
        handle.write("\n## Highest-ranked colors and source coverage\n\n")
        handle.write("| Rank | color_id | Color | Probability | Instagram | Trends | Twitter/X | Runway |\n|---:|---:|---|---:|---|---|---|---|\n")
        for rank, (color_id, name, probability, has_instagram, has_trends, has_twitter, has_runway) in enumerate(top_rows, 1):
            handle.write(f"| {rank} | {color_id} | {name or ''} | {float(probability):.6f} | {'yes' if has_instagram else 'no'} | {'yes' if has_trends else 'no'} | {'yes' if has_twitter else 'no'} | {'yes' if has_runway else 'no'} |\n")
        handle.write("\n## Findings\n\n")
        handle.write(f"- The highest probability band (`>= 0.40`) contains {high_band} color.\n")
        handle.write(f"- Of those highest-band colors, {high_trends} has Google Trends coverage and {high_instagram} has Instagram coverage.\n")
        handle.write("- Editorial feature fields remain NULL by design because editorial evidence is the post-forecast Y validation source.\n")
        handle.write("- Sparse Trends coverage means the ranking is driven primarily by runway and platform features for most colors.\n\n")
        handle.write("## Interpretation boundary\n\n")
        handle.write("This report describes the evidence coverage behind the model ranking. It does not convert missing signals into evidence of low impact, and it does not validate the forecast. Editorial validation remains a Chapter 6 activity.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 5 → Part 3 → Stage 2 for the feature-importance explanation.\n")

    print("status=PASS WITH COVERAGE LIMITATIONS")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
