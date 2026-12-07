"""Final validation and controlled publication for the SS2026 platform signal."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_batch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

INPUT = ROOT / "files/ch4_part2_stage1c_ss2026_platform_signal_enriched_20261204.csv"
REPORT = ROOT / "files/ch4_part2_stage1d_ss2026_platform_signal_publication_20261204.md"
START = "2025-08-01"
END = "2025-12-01"

TARGET_FIELDS = [
    "platform_id", "color_id", "time_bucket_start", "time_bucket_end",
    "mention_count", "weighted_engagement", "velocity_score",
    "persistence_score", "avg_sentiment", "lead_lag_index", "spike_flag", "run_id",
]


def nullable_float(value: str):
    return None if value in (None, "") else float(value)


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit("Stage 1C output is empty")

    run_ids = {row["run_id"] for row in rows}
    if len(run_ids) != 1:
        raise SystemExit(f"Stage 1C output must contain one run_id; found {run_ids}")
    run_id = next(iter(run_ids))
    keys = {(r["platform_id"], r["color_id"], r["time_bucket_start"], r["run_id"]) for r in rows}
    if len(keys) != len(rows):
        raise SystemExit("Stage 1C output contains duplicate platform/color/day/run keys")
    if any(not row[field] for row in rows for field in ["platform_id", "color_id", "time_bucket_start", "time_bucket_end", "mention_count", "run_id"]):
        raise SystemExit("Stage 1C output contains blank required publication fields")
    if any(row["time_bucket_start"] < START or row["time_bucket_start"] >= END for row in rows):
        raise SystemExit("Stage 1C output contains a date outside the SS2026 input window")

    details = [f"Staged rows: {len(rows):,}", f"Run UUID: `{run_id}`"]
    conn = psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15)
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("SELECT finished_at FROM public.runs WHERE run_id = %s::uuid FOR UPDATE", (run_id,))
                run_row = cur.fetchone()
                if run_row is None:
                    raise ValueError(f"Run UUID not found: {run_id}")
                if run_row[0] is not None:
                    raise ValueError(f"Run is already closed: {run_id}")

                color_ids = [row["color_id"] for row in rows]
                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM public.color_canonical
                    WHERE color_id = ANY(%s::bigint[])
                    """,
                    (color_ids,),
                )
                canonical_count = cur.fetchone()[0]
                if canonical_count != len(set(color_ids)):
                    raise ValueError(f"Canonical color references found {canonical_count}; expected {len(set(color_ids))}")

                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM public.platform_color_signal
                    WHERE run_id = %s::uuid
                    """,
                    (run_id,),
                )
                existing_count = cur.fetchone()[0]
                if existing_count:
                    raise ValueError(f"Target already contains {existing_count} rows for run {run_id}")

                execute_batch(
                    cur,
                    """
                    INSERT INTO public.platform_color_signal (
                        platform_id, color_id, time_bucket_start, time_bucket_end,
                        mention_count, weighted_engagement, velocity_score,
                        persistence_score, avg_sentiment, lead_lag_index, spike_flag, run_id
                    )
                    VALUES (%s::smallint, %s::bigint, %s::date, %s::date,
                            %s::bigint, %s::real, %s::real, %s::real,
                            %s::real, %s::real, %s::boolean, %s::uuid)
                    """,
                    [
                        (
                            int(row["platform_id"]), int(row["color_id"]), row["time_bucket_start"], row["time_bucket_end"],
                            int(row["mention_count"]), nullable_float(row["weighted_engagement"]), nullable_float(row["velocity_score"]),
                            nullable_float(row["persistence_score"]), nullable_float(row["avg_sentiment"]), nullable_float(row["lead_lag_index"]),
                            row["spike_flag"].lower() == "true", run_id,
                        )
                        for row in rows
                    ],
                    page_size=500,
                )

                cur.execute("SELECT COUNT(*) FROM public.platform_color_signal WHERE run_id = %s::uuid", (run_id,))
                inserted_count = cur.fetchone()[0]
                if inserted_count != len(rows):
                    raise ValueError(f"Post-publication count {inserted_count} does not equal staged count {len(rows)}")

                cur.execute(
                    """
                    UPDATE public.runs
                    SET finished_at = NOW(),
                        params_json = params_json || %s::jsonb,
                        notes = COALESCE(notes, '') || ' Stage 1D SS2026 platform_color_signal publication completed.'
                    WHERE run_id = %s::uuid
                    """,
                    (json.dumps({"published_rows": len(rows), "target_table": "platform_color_signal", "window_start": START, "window_end_exclusive": END}), run_id),
                )
                details.extend([
                    f"Canonical color references validated: {canonical_count:,}",
                    f"Published rows: {inserted_count:,}",
                    "Target natural-key validation: PASS",
                    "Run closeout: completed",
                ])
        with REPORT.open("w", encoding="utf-8") as handle:
            handle.write("# Chapter 4 → Part 2 → Stage 1D — SS2026 platform signal publication\n\n")
            handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
            handle.write("## Status: **PASS**\n\n")
            handle.write("The publication was transactional. All target rows were inserted and verified before the run was closed.\n\n")
            for item in details:
                handle.write(f"- {item}\n")
            handle.write("\nNo source social tables were modified.\n")
        print("status=PASS")
        print(f"published_rows={len(rows)}")
        print(f"report={REPORT}")
    except Exception as exc:
        conn.rollback()
        with REPORT.open("w", encoding="utf-8") as handle:
            handle.write("# Chapter 4 → Part 2 → Stage 1D — SS2026 platform signal publication\n\n")
            handle.write("## Status: **FAILED — transaction rolled back**\n\n")
            handle.write(f"Error: `{type(exc).__name__}: {exc}`\n")
        print(f"status=FAILED error={type(exc).__name__}: {exc}")
        print(f"report={REPORT}")
        raise SystemExit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
