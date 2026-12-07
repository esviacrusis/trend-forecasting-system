"""Read-only SS2026 social/platform signal readiness audit."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

REPORT = ROOT / "files/ch4_part2_stage1_ss2026_social_platform_signal_readiness_20261204.md"
START = "2025-08-01"
END = "2025-12-01"


def main() -> None:
    observations: list[str] = []
    failures: list[str] = []
    try:
        with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), current_user")
                database, user = cur.fetchone()
                observations.append(f"Connected to `{database}` as `{user}`.")

                cur.execute(
                    """
                    SELECT p.name, COUNT(*)
                    FROM public.social_posts sp
                    JOIN public.platforms p ON p.platform_id = sp.platform_id
                    WHERE sp.created_at >= %s::timestamptz
                      AND sp.created_at < %s::timestamptz
                    GROUP BY p.name
                    ORDER BY p.name
                    """,
                    (START, END),
                )
                posts = {name: count for name, count in cur.fetchall()}

                cur.execute(
                    """
                    SELECT p.name, COUNT(DISTINCT spe.post_id), COUNT(*)
                    FROM public.social_posts sp
                    JOIN public.platforms p ON p.platform_id = sp.platform_id
                    JOIN public.social_post_extractions spe ON spe.post_id = sp.post_id
                    WHERE sp.created_at >= %s::timestamptz
                      AND sp.created_at < %s::timestamptz
                    GROUP BY p.name
                    ORDER BY p.name
                    """,
                    (START, END),
                )
                linked = {name: (distinct_posts, extraction_rows) for name, distinct_posts, extraction_rows in cur.fetchall()}

                cur.execute(
                    """
                    SELECT p.name, COUNT(*)
                    FROM public.social_posts sp
                    JOIN public.platforms p ON p.platform_id = sp.platform_id
                    JOIN public.social_post_extractions spe ON spe.post_id = sp.post_id
                    WHERE sp.created_at >= %s::timestamptz
                      AND sp.created_at < %s::timestamptz
                      AND spe.detected_color_ids IS NOT NULL
                      AND cardinality(spe.detected_color_ids) > 0
                    GROUP BY p.name
                    ORDER BY p.name
                    """,
                    (START, END),
                )
                mapped = {name: count for name, count in cur.fetchall()}

                cur.execute(
                    """
                    SELECT p.name, COUNT(*), COUNT(DISTINCT pcs.run_id)
                    FROM public.platform_color_signal pcs
                    JOIN public.platforms p ON p.platform_id = pcs.platform_id
                    WHERE pcs.time_bucket_start >= %s::date
                      AND pcs.time_bucket_start < %s::date
                    GROUP BY p.name
                    ORDER BY p.name
                    """,
                    (START, END),
                )
                signals = {name: (count, runs) for name, count, runs in cur.fetchall()}

                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM public.platform_color_signal
                    WHERE time_bucket_start >= %s::date
                      AND time_bucket_start < %s::date
                    """,
                    (START, END),
                )
                total_signal_rows = cur.fetchone()[0]

                for platform in sorted(set(posts) | set(linked) | set(signals)):
                    observations.append(
                        f"{platform}: posts={posts.get(platform, 0):,}; extraction-linked posts={linked.get(platform, (0, 0))[0]:,}; extraction rows={linked.get(platform, (0, 0))[1]:,}; mapped extraction rows={mapped.get(platform, 0):,}; platform_color_signal rows={signals.get(platform, (0, 0))[0]:,}."
                    )
                if total_signal_rows == 0:
                    failures.append("No SS2026 platform_color_signal rows exist for the approved input window.")
    except Exception as exc:
        REPORT.write_text(
            "# Chapter 4 → Part 2 → Stage 1 — SS2026 social/platform signal readiness\n\n"
            "## Status: **BLOCKED**\n\n"
            f"Connection or audit error: `{type(exc).__name__}: {exc}`\n",
            encoding="utf-8",
        )
        print(f"status=BLOCKED error={type(exc).__name__}: {exc}")
        raise SystemExit(2)

    status = "PASS WITH READINESS BLOCKER" if failures else "PASS"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 1 — SS2026 social/platform signal readiness\n\n")
        handle.write(f"Execution date: 2026-12-04 (America/Los_Angeles)  \nWindow: {START} through 2025-11-30  \n")
        handle.write(f"Status: **{status}**  \nExecution type: read-only audit; no social-table changes\n\n")
        handle.write("## Findings\n\n")
        for item in observations:
            handle.write(f"- {item}\n")
        handle.write("\n## Readiness decision\n\n")
        if failures:
            for item in failures:
                handle.write(f"- {item}\n")
            handle.write("\nRaw social records are eligible SS2026 candidates, but they are not yet available to `build_engineered_features.py` because that builder reads the derived `platform_color_signal` layer. Build and validate a dedicated SS2026 platform-signal run before feature construction.\n")
        else:
            handle.write("SS2026 platform signal rows exist for the approved window. Proceed to NBS/run-lineage validation and feature handoff.\n")
        handle.write("\n## Next action\n\n")
        handle.write("Build the SS2026 platform-color signal from eligible social posts and validated extractions, assign a new controlled run UUID, and validate its NBS/color coverage before using it in engineered features.\n")

    print(f"status={status}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
