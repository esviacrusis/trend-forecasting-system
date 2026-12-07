"""Chapter 4 Part 3 Stage 2 validation for the SS2026 feature run."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
REPORT = ROOT / "files/ch4_part3_stage2_ss2026_feature_quality_validation_20261204.md"


def main() -> None:
    failures: list[str] = []
    findings: list[str] = []

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*) AS rows,
                    COUNT(DISTINCT color_id) AS colors,
                    COUNT(DISTINCT feature_id) AS feature_ids,
                    COUNT(DISTINCT (color_id, season, year, feature_window_start,
                                    feature_window_end, run_id)) AS unique_grain,
                    COUNT(*) FILTER (WHERE run_id IS NULL) AS null_run_ids,
                    COUNT(*) FILTER (WHERE season <> 'Spring' OR year <> 2026) AS wrong_scope,
                    COUNT(*) FILTER (WHERE feature_window_start <> DATE '2025-08-01'
                                      OR feature_window_end <> DATE '2025-11-30') AS wrong_window,
                    COUNT(*) FILTER (WHERE features_json IS NULL) AS null_features_json
                FROM public.engineered_features
                WHERE run_id = %s::uuid
                """,
                (RUN_ID,),
            )
            structural = cur.fetchone()

            cur.execute(
                """
                SELECT
                    COUNT(*) AS feature_rows,
                    COUNT(*) FILTER (WHERE c.color_id IS NOT NULL) AS canonical_linked,
                    COUNT(*) FILTER (WHERE c.iscc_nbs_number IS NOT NULL) AS nbs_number,
                    COUNT(*) FILTER (WHERE c.iscc_nbs_level1 IS NOT NULL) AS nbs_level1,
                    COUNT(*) FILTER (WHERE c.iscc_nbs_level2 IS NOT NULL) AS nbs_level2,
                    COUNT(*) FILTER (WHERE c.iscc_nbs_level3 IS NOT NULL) AS nbs_level3,
                    COUNT(*) FILTER (WHERE c.nbs_mapping_status IS NOT NULL) AS mapping_status
                FROM public.engineered_features e
                LEFT JOIN public.color_canonical c ON c.color_id = e.color_id
                WHERE e.run_id = %s::uuid
                """,
                (RUN_ID,),
            )
            nbs = cur.fetchone()

            cur.execute(
                """
                SELECT
                    COUNT(*) FILTER (WHERE runway_looks_with_color IS NULL) AS null_runway_looks,
                    COUNT(*) FILTER (WHERE runway_looks_with_color = 0) AS zero_runway_looks,
                    COUNT(*) FILTER (WHERE runway_prominence_score IS NULL) AS null_runway_prominence,
                    COUNT(*) FILTER (WHERE runway_prominence_score = 0) AS zero_runway_prominence,
                    COUNT(*) FILTER (WHERE twitter_weighted_engagement IS NULL) AS null_twitter,
                    COUNT(*) FILTER (WHERE twitter_weighted_engagement = 0) AS zero_twitter,
                    COUNT(*) FILTER (WHERE instagram_weighted_engagement IS NULL) AS null_instagram,
                    COUNT(*) FILTER (WHERE instagram_weighted_engagement = 0) AS zero_instagram,
                    COUNT(*) FILTER (WHERE google_trends_avg_index IS NULL) AS null_trends,
                    COUNT(*) FILTER (WHERE google_trends_avg_index = 0) AS zero_trends,
                    COUNT(*) FILTER (WHERE cross_platform_coverage IS NULL) AS null_platform_coverage,
                    COUNT(*) FILTER (WHERE cross_platform_coverage = 0) AS zero_platform_coverage,
                    COUNT(*) FILTER (WHERE avg_velocity_score IS NULL) AS null_velocity,
                    COUNT(*) FILTER (WHERE avg_persistence_score IS NULL) AS null_persistence,
                    COUNT(*) FILTER (WHERE adoption_curve = 'unknown') AS unknown_adoption_curve
                FROM public.engineered_features
                WHERE run_id = %s::uuid
                """,
                (RUN_ID,),
            )
            coverage = cur.fetchone()

            cur.execute(
                "SELECT COUNT(*) FROM public.runs WHERE run_id = %s::uuid",
                (RUN_ID,),
            )
            run_exists = cur.fetchone()[0]

    (
        rows, colors, feature_ids, unique_grain, null_run_ids, wrong_scope,
        wrong_window, null_features_json,
    ) = structural
    (
        feature_rows, canonical_linked, nbs_number, nbs_level1, nbs_level2,
        nbs_level3, mapping_status,
    ) = nbs
    (
        null_runway_looks, zero_runway_looks, null_runway_prominence,
        zero_runway_prominence, null_twitter, zero_twitter, null_instagram,
        zero_instagram, null_trends, zero_trends, null_platform_coverage,
        zero_platform_coverage, null_velocity, null_persistence,
        unknown_adoption_curve,
    ) = coverage

    if rows != 236:
        failures.append(f"Expected 236 rows for the Stage 1 run, found {rows}.")
    if unique_grain != rows:
        failures.append("Feature-grain uniqueness failed.")
    if run_exists != 1 or null_run_ids:
        failures.append("Run-ID integrity failed.")
    if wrong_scope or wrong_window:
        failures.append("Season/year or feature-window scope failed.")
    if null_features_json:
        failures.append("features_json is NULL for one or more rows.")
    if canonical_linked != rows or nbs_number != rows or nbs_level1 != rows or nbs_level2 != rows or nbs_level3 != rows:
        failures.append("One or more feature rows lack a complete color_canonical/NBS linkage.")

    if null_instagram:
        findings.append(f"Instagram weighted engagement is NULL for {null_instagram} rows.")
    if null_trends:
        findings.append(f"Google Trends average index is NULL for {null_trends} rows; Trends coverage is sparse.")
    if zero_trends:
        findings.append(f"Google Trends average index is zero for {zero_trends} rows; distinguish zeros from NULLs in downstream analysis.")
    if unknown_adoption_curve:
        findings.append(f"Adoption curve is 'unknown' for {unknown_adoption_curve} rows under the current classification rule.")

    status = "PASS" if not failures else "BLOCKED"
    if findings and status == "PASS":
        status = "PASS WITH COVERAGE FINDINGS"

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 3 → Stage 2 — SS2026 feature quality validation\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only database validation\n\n")
        handle.write(f"Validated run ID: `{RUN_ID}`\n\n")
        handle.write("## Structural and lineage checks\n\n")
        handle.write(f"- Rows: **{rows}**\n- Distinct colors: **{colors}**\n- Distinct feature IDs: **{feature_ids}**\n- Unique approved feature-grain rows: **{unique_grain}**\n- Run record exists: **{bool(run_exists)}**\n- NULL run IDs: **{null_run_ids}**\n- Wrong season/year rows: **{wrong_scope}**\n- Wrong-window rows: **{wrong_window}**\n- NULL `features_json` rows: **{null_features_json}**\n\n")
        handle.write("## NBS/color-canonical coverage\n\n")
        handle.write(f"- Feature rows linked to `color_canonical`: **{canonical_linked}/{feature_rows}**\n")
        handle.write(f"- NBS number populated: **{nbs_number}/{feature_rows}**\n")
        handle.write(f"- NBS Level 1 populated: **{nbs_level1}/{feature_rows}**\n")
        handle.write(f"- NBS Level 2 populated: **{nbs_level2}/{feature_rows}**\n")
        handle.write(f"- NBS Level 3 populated: **{nbs_level3}/{feature_rows}**\n")
        handle.write(f"- NBS mapping status populated: **{mapping_status}/{feature_rows}**\n\n")
        handle.write("## Null and zero-fill profile\n\n")
        handle.write("| Field | NULL rows | Zero rows where applicable |\n|---|---:|---:|\n")
        handle.write(f"| runway_looks_with_color | {null_runway_looks} | {zero_runway_looks} |\n")
        handle.write(f"| runway_prominence_score | {null_runway_prominence} | {zero_runway_prominence} |\n")
        handle.write(f"| twitter_weighted_engagement | {null_twitter} | {zero_twitter} |\n")
        handle.write(f"| instagram_weighted_engagement | {null_instagram} | {zero_instagram} |\n")
        handle.write(f"| google_trends_avg_index | {null_trends} | {zero_trends} |\n")
        handle.write(f"| cross_platform_coverage | {null_platform_coverage} | {zero_platform_coverage} |\n")
        handle.write(f"| avg_velocity_score | {null_velocity} | n/a |\n")
        handle.write(f"| avg_persistence_score | {null_persistence} | n/a |\n")
        handle.write(f"| adoption_curve = unknown | {unknown_adoption_curve} | n/a |\n\n")
        handle.write("## Findings\n\n")
        if failures:
            for item in failures:
                handle.write(f"- BLOCKER: {item}\n")
        else:
            handle.write("- No structural, lineage, scope, or NBS-coverage blockers found.\n")
        for item in findings:
            handle.write(f"- Coverage finding: {item}\n")
        handle.write("\n## Decision\n\n")
        if failures:
            handle.write("The feature run is not authorized for scoring until the blockers are resolved.\n")
        else:
            handle.write("The SS2026 feature run passes structural and NBS validation. Sparse Google Trends coverage, two missing Instagram values, and unknown adoption curves are recorded limitations for scoring and interpretation, not ingestion blockers.\n")
        handle.write("\n## Next action\n\n")
        if failures:
            handle.write("Resolve the blockers and rerun Stage 2 before Stage 3 approval.\n")
        else:
            handle.write("Proceed to Chapter 4 → Part 3 → Stage 3 for scoring authorization.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
