"""Read-only Stage 0 contract audit for the SS2026 feature build."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

BUILDER = ROOT / "build_engineered_features.py"
REPORT = ROOT / "files/ch4_part3_stage0_ss2026_engineered_feature_contract_20261204.md"
PLATFORM_RUN = "e40c7330-fc0e-49f2-b366-319082d9c905"
TRENDS_RUN = "e3596488-85d0-410c-9597-7803ad316514"


def main() -> None:
    code = BUILDER.read_text(encoding="utf-8")
    hardcoded_legacy_window = bool(re.search(r"date\(2024,\s*8,\s*1\).*date\(2024,\s*11,\s*30\)", code, re.S))
    has_window_args = "--feature-window-start" in code and "--feature-window-end" in code
    has_scope_args = "--season" in code and "--year" in code
    failures = []
    observations = []
    if hardcoded_legacy_window:
        failures.append("build_engineered_features.py still contains the legacy hardcoded 2024-08-01 through 2024-11-30 window.")
    if not has_window_args:
        failures.append("build_engineered_features.py does not expose --feature-window-start and --feature-window-end arguments.")
    if not has_scope_args:
        failures.append("build_engineered_features.py does not expose explicit --season and --year scope arguments.")

    try:
        with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM public.shows WHERE source = 'vogue' AND season = 'Spring' AND year = 2026")
                show_count = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM public.runway_color_presence p JOIN public.shows s ON s.show_id = p.show_id WHERE s.source = 'vogue' AND s.season = 'Spring' AND s.year = 2026")
                presence_count = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM public.platform_color_signal WHERE run_id = %s::uuid", (PLATFORM_RUN,))
                platform_count = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM public.trends_signal WHERE run_id = %s::uuid", (TRENDS_RUN,))
                trends_count = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM public.engineered_features WHERE season = 'Spring' AND year = 2026")
                existing_features = cur.fetchone()[0]
                observations.extend([
                    f"SS2026 Vogue shows: {show_count:,}",
                    f"SS2026 Vogue runway_color_presence rows: {presence_count:,}",
                    f"SS2026 platform_color_signal rows under run {PLATFORM_RUN}: {platform_count:,}",
                    f"SS2026 trends_signal rows under run {TRENDS_RUN}: {trends_count:,}",
                    f"Existing Spring 2026 engineered_features rows: {existing_features:,}",
                ])
    except Exception as exc:
        observations.append(f"Database contract counts could not be queried: {type(exc).__name__}: {exc}")
        failures.append("Live database contract verification was unavailable.")

    status = "BLOCKED — implementation prerequisite" if failures else "PASS"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 3 → Stage 0 — SS2026 engineered-feature contract\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only code and database contract audit\n\n")
        handle.write("## Approved contract\n\n")
        handle.write("- Feature grain: `(color_id, season, year, feature_window_start, feature_window_end, run_id)`.\n")
        handle.write("- Season/year source of truth: `shows` joined to `runway_color_presence`.\n")
        handle.write("- SS2026 database season/year: `Spring`, `2026`.\n")
        handle.write("- Feature window: `2025-08-01` through `2025-11-30`.\n")
        handle.write("- X sources: Vogue/runway, `platform_color_signal`, and `trends_signal`.\n")
        handle.write("- Editorial and retail: excluded from same-forecast X; editorial remains post-cutoff Y; retail is deferred.\n\n")
        handle.write("## Source readiness\n\n")
        for item in observations:
            handle.write(f"- {item}\n")
        handle.write("\n## Findings\n\n")
        if failures:
            for item in failures:
                handle.write(f"- {item}\n")
            handle.write("\nThe SS2026 feature run must not be executed until the builder is parameterized for explicit season/year and feature-window values.\n")
        else:
            handle.write("No contract failures found.\n")
        handle.write("\n## Next action\n\n")
        if failures:
            handle.write("Resolve the listed contract failures, then rerun Stage 0 before Chapter 4 → Part 3 → Stage 1.\n")
        else:
            handle.write("Stage 0 is complete. Proceed to Chapter 4 → Part 3 → Stage 1 for the controlled SS2026 feature-build execution.\n")

    print(f"status={status}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
