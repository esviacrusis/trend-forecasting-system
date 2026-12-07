"""Read-only SS2026 Google Trends readiness audit."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

REPORT = ROOT / "files/ch4_part2_stage2_ss2026_google_trends_readiness_20261204.md"
START = "2025-08-01"
END = "2025-12-01"


def main() -> None:
    try:
        with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), current_user")
                database, user = cur.fetchone()

                cur.execute(
                    """
                    SELECT COUNT(*), COUNT(DISTINCT color_id), COUNT(DISTINCT run_id)
                    FROM public.google_trends_timeseries
                    WHERE date >= %s::date AND date < %s::date
                    """,
                    (START, END),
                )
                timeseries_count, timeseries_colors, timeseries_runs = cur.fetchone()

                cur.execute(
                    """
                    SELECT run_id, COUNT(*)
                    FROM public.google_trends_timeseries
                    WHERE date >= %s::date AND date < %s::date
                    GROUP BY run_id
                    ORDER BY run_id
                    """,
                    (START, END),
                )
                timeseries_run_counts = cur.fetchall()

                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM public.google_trends_timeseries gt
                    LEFT JOIN public.color_canonical c ON c.color_id = gt.color_id
                    WHERE gt.date >= %s::date AND gt.date < %s::date
                      AND c.color_id IS NULL
                    """,
                    (START, END),
                )
                invalid_timeseries_colors = cur.fetchone()[0]

                cur.execute(
                    """
                    SELECT COUNT(*), COUNT(DISTINCT color_id), COUNT(DISTINCT run_id)
                    FROM public.trends_signal
                    WHERE window_start >= %s::date
                      AND window_end < %s::date
                    """,
                    (START, END),
                )
                signal_count, signal_colors, signal_runs = cur.fetchone()

                cur.execute(
                    """
                    SELECT run_id, COUNT(*)
                    FROM public.trends_signal
                    WHERE window_start >= %s::date
                      AND window_end < %s::date
                    GROUP BY run_id
                    ORDER BY run_id
                    """,
                    (START, END),
                )
                signal_run_counts = cur.fetchall()

                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM public.trends_signal s
                    LEFT JOIN public.color_canonical c ON c.color_id = s.color_id
                    WHERE s.window_start >= %s::date
                      AND s.window_end < %s::date
                      AND c.color_id IS NULL
                    """,
                    (START, END),
                )
                invalid_signal_colors = cur.fetchone()[0]

                all_run_ids = [str(run_id) for run_id, _ in timeseries_run_counts + signal_run_counts if run_id]
                run_details = []
                if all_run_ids:
                    cur.execute(
                        """
                        SELECT run_id, pipeline_name, finished_at, params_json
                        FROM public.runs
                        WHERE run_id = ANY(%s::uuid[])
                        ORDER BY run_id
                        """,
                        (all_run_ids,),
                    )
                    run_details = cur.fetchall()

        failures = []
        if timeseries_count == 0:
            failures.append("No SS2026-window rows exist in google_trends_timeseries.")
        if invalid_timeseries_colors:
            failures.append(f"google_trends_timeseries has {invalid_timeseries_colors} invalid canonical color references.")
        if signal_count == 0:
            failures.append("No SS2026-window rows exist in trends_signal.")
        if invalid_signal_colors:
            failures.append(f"trends_signal has {invalid_signal_colors} invalid canonical color references.")

        status = "PASS" if not failures else "PASS WITH READINESS BLOCKER"
        with REPORT.open("w", encoding="utf-8") as handle:
            handle.write("# Chapter 4 → Part 2 → Stage 2 — SS2026 Google Trends readiness\n\n")
            handle.write("Execution date: 2026-12-04 (America/Los_Angeles)  \n")
            handle.write(f"Window: {START} through 2025-11-30  \nStatus: **{status}**  \n")
            handle.write("Execution type: read-only audit; no Google Trends table changes\n\n")
            handle.write(f"- Connected to `{database}` as `{user}`.\n")
            handle.write(f"- `google_trends_timeseries`: **{timeseries_count:,}** rows / **{timeseries_colors:,}** colors / **{timeseries_runs:,}** run IDs.\n")
            handle.write(f"- `trends_signal`: **{signal_count:,}** rows / **{signal_colors:,}** colors / **{signal_runs:,}** run IDs.\n")
            handle.write(f"- Invalid timeseries color references: **{invalid_timeseries_colors:,}**.\n")
            handle.write(f"- Invalid signal color references: **{invalid_signal_colors:,}**.\n\n")
            handle.write("## Run coverage\n\n")
            handle.write("### Timeseries runs\n\n")
            for run_id, count in timeseries_run_counts:
                handle.write(f"- `{run_id}`: {count:,} rows\n")
            if not timeseries_run_counts:
                handle.write("- None.\n")
            handle.write("\n### Signal runs\n\n")
            for run_id, count in signal_run_counts:
                handle.write(f"- `{run_id}`: {count:,} rows\n")
            if not signal_run_counts:
                handle.write("- None.\n")
            handle.write("\n### Registered run metadata\n\n")
            for run_id, pipeline_name, finished_at, params_json in run_details:
                handle.write(f"- `{run_id}` — `{pipeline_name}`, closed={finished_at is not None}, params={params_json}\n")
            if not run_details:
                handle.write("- No matching registered run records found.\n")
            handle.write("\n## Findings and next action\n\n")
            if failures:
                for failure in failures:
                    handle.write(f"- {failure}\n")
                handle.write("\nThe source/target Google Trends tables require a dedicated SS2026 load or signal build before engineered-feature construction. Do not reuse an SS2025 run ID for SS2026.\n")
            else:
                handle.write("Both Google Trends tables contain SS2026-window data with valid canonical color references. Confirm that the run metadata is dedicated to SS2026 before handoff.\n")

        print(f"status={status}")
        print(f"report={REPORT}")
    except Exception as exc:
        REPORT.write_text(
            "# Chapter 4 → Part 2 → Stage 2 — SS2026 Google Trends readiness\n\n"
            "## Status: **BLOCKED**\n\n"
            f"Connection or audit error: `{type(exc).__name__}: {exc}`\n",
            encoding="utf-8",
        )
        print(f"status=BLOCKED error={type(exc).__name__}: {exc}")
        print(f"report={REPORT}")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
