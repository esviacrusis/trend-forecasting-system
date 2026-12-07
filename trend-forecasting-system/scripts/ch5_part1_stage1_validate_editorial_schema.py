"""Chapter 5 Part 1 Stage 1: validate editorial model/schema compatibility."""

from __future__ import annotations

import sys
from pathlib import Path

import joblib
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config
from model_pipeline_common import FEATURE_COLUMNS

RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
ARTIFACT = ROOT / "artifacts/trend_model_editorial_ss2025_20261204.joblib"
REPORT = ROOT / "files/ch5_part1_stage1_ss2026_editorial_schema_compatibility_20261204.md"


def main() -> None:
    artifact = joblib.load(ARTIFACT)
    artifact_features = artifact.get("feature_columns", [])
    failures: list[str] = []
    findings: list[str] = []

    if artifact_features != FEATURE_COLUMNS:
        failures.append("The editorial artifact feature list does not match model_pipeline_common.FEATURE_COLUMNS.")

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*),
                    COUNT(*) FILTER (WHERE runway_looks_with_color IS NOT NULL),
                    COUNT(*) FILTER (WHERE runway_prominence_score IS NOT NULL),
                    COUNT(*) FILTER (WHERE editorial_mention_count IS NOT NULL),
                    COUNT(*) FILTER (WHERE editorial_weighted_score IS NOT NULL),
                    COUNT(*) FILTER (WHERE twitter_weighted_engagement IS NOT NULL),
                    COUNT(*) FILTER (WHERE instagram_weighted_engagement IS NOT NULL),
                    COUNT(*) FILTER (WHERE cross_platform_coverage IS NOT NULL),
                    COUNT(*) FILTER (WHERE avg_velocity_score IS NOT NULL),
                    COUNT(*) FILTER (WHERE avg_persistence_score IS NOT NULL),
                    COUNT(*) FILTER (WHERE google_trends_avg_index IS NOT NULL),
                    COUNT(*) FILTER (WHERE google_trends_acceleration IS NOT NULL),
                    COUNT(*) FILTER (WHERE time_to_peak_days IS NOT NULL),
                    COUNT(*) FILTER (WHERE features_json IS NOT NULL),
                    COUNT(*) FILTER (WHERE features_json ? 'avg_sentiment'),
                    COUNT(*) FILTER (WHERE features_json ? 'google_trends_peak_index')
                FROM public.engineered_features
                WHERE run_id = %s::uuid
                  AND season = 'Spring'
                  AND year = 2026
                """,
                (RUN_ID,),
            )
            values = cur.fetchone()
            cur.execute(
                """
                SELECT DISTINCT jsonb_object_keys(features_json)
                FROM public.engineered_features
                WHERE run_id = %s::uuid
                ORDER BY 1
                """,
                (RUN_ID,),
            )
            json_keys = [row[0] for row in cur.fetchall()]

    (
        rows, runway_looks, runway_prominence, editorial_mentions,
        editorial_weighted, twitter, instagram, cross_platform, velocity,
        persistence, trends_avg, trends_acceleration, time_to_peak,
        features_json, sentiment_key, trends_peak_key,
    ) = values

    if rows != 236:
        failures.append(f"Expected 236 SS2026 rows, found {rows}.")
    direct_coverage = {
        "runway_looks_with_color": runway_looks,
        "runway_prominence_score": runway_prominence,
        "editorial_mention_count": editorial_mentions,
        "editorial_weighted_score": editorial_weighted,
        "twitter_weighted_engagement": twitter,
        "instagram_weighted_engagement": instagram,
        "cross_platform_coverage": cross_platform,
        "avg_velocity_score": velocity,
        "avg_persistence_score": persistence,
        "google_trends_avg_index": trends_avg,
        "google_trends_acceleration": trends_acceleration,
        "time_to_peak_days": time_to_peak,
    }
    if any(count != rows for count in direct_coverage.values()):
        findings.append("At least one direct database feature has incomplete non-NULL coverage.")
    if sentiment_key != rows:
        findings.append(f"sentiment_mean is derived from features_json.avg_sentiment; the key is present for {sentiment_key}/{rows} rows.")
    if trends_peak_key != rows:
        findings.append(f"search_peak is derived from features_json.google_trends_peak_index; the key is present for {trends_peak_key}/{rows} rows and will otherwise be zero-filled by prepare_features().")
    if not json_keys:
        failures.append("features_json contains no keys for the SS2026 feature run.")

    status = "PASS" if not failures and not findings else "PASS WITH COMPATIBILITY FINDINGS" if not failures else "BLOCKED"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 5 → Part 1 → Stage 1 — SS2026 editorial schema compatibility\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only model/artifact and database schema audit\n\n")
        handle.write(f"- Selected artifact: `{ARTIFACT.relative_to(ROOT)}`\n- Feature run: `{RUN_ID}`\n- Artifact feature count: **{len(artifact_features)}**\n- Expected feature count: **{len(FEATURE_COLUMNS)}**\n- Artifact schema exact match: **{artifact_features == FEATURE_COLUMNS}**\n\n")
        handle.write("## Feature compatibility\n\n")
        handle.write("| Model feature | Source in SS2026 run | Coverage |\n|---|---|---:|\n")
        for name, count in direct_coverage.items():
            handle.write(f"| `{name}` | `engineered_features.{name}` | {count}/{rows} |\n")
        handle.write(f"| `sentiment_mean` | `features_json.avg_sentiment` | {sentiment_key}/{rows} |\n")
        handle.write(f"| `search_peak` | `features_json.google_trends_peak_index` | {trends_peak_key}/{rows} |\n\n")
        handle.write("## JSON keys observed\n\n")
        handle.write(", ".join(f"`{key}`" for key in json_keys) + "\n\n")
        handle.write("## Findings and decision\n\n")
        for failure in failures:
            handle.write(f"- BLOCKER: {failure}\n")
        for finding in findings:
            handle.write(f"- Compatibility finding: {finding}\n")
        if not failures:
            handle.write("- The editorial artifact and SS2026 feature run are structurally compatible for the existing preparation pipeline.\n")
            handle.write("- The missing `google_trends_peak_index` key means `search_peak` will be zero-filled for this run; this is a documented coverage limitation and should be retained in the scoring report.\n")
        handle.write("\n## Next action\n\n")
        if failures:
            handle.write("Resolve the schema blockers before scoring authorization.\n")
        else:
            handle.write("Proceed to Chapter 5 → Part 1 → Stage 2 to freeze prediction lineage and define the editorial scoring run metadata.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
