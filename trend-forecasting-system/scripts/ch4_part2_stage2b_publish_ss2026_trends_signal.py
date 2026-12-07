"""Build and publish the SS2026 Google Trends signal."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

START = date(2025, 8, 1)
END = date(2025, 11, 30)
END_EXCLUSIVE = date(2025, 12, 1)
REPORT = ROOT / "files/ch4_part2_stage2b_ss2026_trends_signal_publication_20261204.md"


def linear_slope(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    x_mean = (len(values) - 1) / 2
    y_mean = sum(values) / len(values)
    numerator = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(values))
    denominator = sum((i - x_mean) ** 2 for i in range(len(values)))
    return numerator / denominator if denominator else 0.0


def main() -> None:
    conn = psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15)
    run_id = None
    details: list[str] = []
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT gt.color_id, gt.date, gt.interest_index, gt.run_id,
                           c.iscc_nbs_number
                    FROM public.google_trends_timeseries gt
                    JOIN public.color_canonical c ON c.color_id = gt.color_id
                    WHERE gt.date >= %s::date AND gt.date <= %s::date
                    ORDER BY gt.color_id, gt.date
                    """,
                    (START, END),
                )
                source_rows = cur.fetchall()
                if not source_rows:
                    raise ValueError("No SS2026 Google Trends timeseries rows found")

                source_run_ids = {str(row[3]) for row in source_rows if row[3]}
                grouped = defaultdict(list)
                for color_id, observation_date, interest_index, source_run_id, nbs_number in source_rows:
                    grouped[int(color_id)].append((observation_date, float(interest_index), str(source_run_id) if source_run_id else "", int(nbs_number)))

                params = {
                    "stage": "Chapter 4 Part 2 Stage 2B",
                    "season": "SS2026",
                    "database_season": "Spring",
                    "year": 2026,
                    "window_start": START.isoformat(),
                    "window_end": END.isoformat(),
                    "source_table": "google_trends_timeseries",
                    "source_run_ids": sorted(source_run_ids),
                    "target_table": "trends_signal",
                    "formula_version": "google_trends_signal_weekly_v1",
                }
                cur.execute(
                    """
                    INSERT INTO public.runs (pipeline_name, params_json, notes)
                    VALUES (%s, %s::jsonb, %s)
                    RETURNING run_id
                    """,
                    ("trends_signal_ss2026_stage2b", json.dumps(params), "SS2026 Google Trends signal build and publication."),
                )
                run_id = str(cur.fetchone()[0])

                signal_rows = []
                for color_id, observations in sorted(grouped.items()):
                    observations.sort(key=lambda item: item[0])
                    values = [item[1] for item in observations]
                    peak_value = max(values)
                    peak_date = next(item[0] for item in observations if item[1] == peak_value)
                    signal_rows.append(
                        (
                            color_id,
                            START,
                            END,
                            None,
                            None,
                            sum(values) / len(values),
                            linear_slope(values) / 100.0,
                            (peak_date - START).days,
                            sum(value > 0 for value in values) / len(values),
                            False,
                            run_id,
                            len(observations),
                            "google_trends_signal_weekly_v1",
                        )
                    )

                if len({row[0] for row in signal_rows}) != len(signal_rows):
                    raise ValueError("Duplicate SS2026 trends-signal color rows")

                cur.execute("SELECT COUNT(*) FROM public.trends_signal WHERE run_id = %s::uuid", (run_id,))
                if cur.fetchone()[0]:
                    raise ValueError("Unexpected existing rows for new signal run")

                cur.executemany(
                    """
                    INSERT INTO public.trends_signal (
                        color_id, window_start, window_end, runway_prominence,
                        social_score, search_score, diffusion_speed, time_to_peak_days,
                        persistence_metric, confirmation_flag, run_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::uuid)
                    """,
                    [row[:11] for row in signal_rows],
                )

                cur.execute("SELECT COUNT(*) FROM public.trends_signal WHERE run_id = %s::uuid", (run_id,))
                published_count = cur.fetchone()[0]
                if published_count != len(signal_rows):
                    raise ValueError(f"Published signal count {published_count} != expected {len(signal_rows)}")

                cur.execute(
                    """
                    UPDATE public.runs
                    SET finished_at = NOW(),
                        params_json = params_json || %s::jsonb,
                        notes = COALESCE(notes, '') || ' SS2026 Trends signal publication completed.'
                    WHERE run_id = %s::uuid
                    """,
                    (json.dumps({"source_observation_count": len(source_rows), "published_rows": published_count, "distinct_colors": len(signal_rows), "publication_status": "passed"}), run_id),
                )
                details = [
                    f"Source timeseries rows: {len(source_rows):,}",
                    f"Source timeseries run IDs: {', '.join(sorted(source_run_ids))}",
                    f"Published trends_signal rows: {published_count:,}",
                    f"Distinct NBS colors: {len(signal_rows):,}",
                    f"Signal run UUID: `{run_id}`",
                    "Runway and social fields: NULL by design; sourced from their own tables.",
                    "Target publication and run closeout: PASS.",
                ]
        with REPORT.open("w", encoding="utf-8") as handle:
            handle.write("# Chapter 4 → Part 2 → Stage 2B — SS2026 Google Trends signal publication\n\n")
            handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
            handle.write("## Status: **PASS**\n\n")
            handle.write("The SS2026 Trends signal was built from the validated timeseries window and published transactionally.\n\n")
            for detail in details:
                handle.write(f"- {detail}\n")
            handle.write("\nFormula version: `google_trends_signal_weekly_v1`.\n")
        print("status=PASS")
        print(f"published_rows={len(signal_rows)}")
        print(f"run_id={run_id}")
        print(f"report={REPORT}")
    except Exception as exc:
        conn.rollback()
        with REPORT.open("w", encoding="utf-8") as handle:
            handle.write("# Chapter 4 → Part 2 → Stage 2B — SS2026 Google Trends signal publication\n\n")
            handle.write("## Status: **FAILED — transaction rolled back**\n\n")
            handle.write(f"Error: `{type(exc).__name__}: {exc}`\n")
        print(f"status=FAILED error={type(exc).__name__}: {exc}")
        print(f"report={REPORT}")
        raise SystemExit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
