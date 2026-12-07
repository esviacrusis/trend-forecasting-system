"""Controlled transactional ingestion for Chapter 4 Part 2 Stage 6."""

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


SHOWS = ROOT / "files/stage4output_vogue_ss2026_shows_load_20261204.csv"
LOOKS = ROOT / "files/stage4output_vogue_ss2026_looks_load_20261204.csv"
PRESENCE = ROOT / "files/stage4output_vogue_ss2026_runway_color_presence_load_20261204.csv"
REPORT = ROOT / "files/stage6output_ch4_part2_ss2026_vogue_ingestion_20261204.md"
RUN_ID = "f412fc8b-1843-438a-8700-6b532689d16a"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_report(status: str, details: list[str], error: str | None = None) -> None:
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 6 — SS2026 Vogue controlled ingestion\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
        handle.write(f"## Status: **{status}**\n\n")
        handle.write("Ingestion order: `shows` → `looks` → `runway_color_presence`.\n\n")
        for detail in details:
            handle.write(f"- {detail}\n")
        if error:
            handle.write(f"\n## Error\n\n`{error}`\n")


def main() -> None:
    shows = read_csv(SHOWS)
    looks = read_csv(LOOKS)
    presence = read_csv(PRESENCE)
    details = [
        f"Staged shows: {len(shows):,}",
        f"Staged looks: {len(looks):,}",
        f"Staged runway color presence rows: {len(presence):,}",
        f"Run UUID: `{RUN_ID}`",
    ]

    try:
        config = Config.from_env()
        with psycopg2.connect(**config.db_connection_params(), connect_timeout=15) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT run_id, finished_at FROM public.runs WHERE run_id = %s::uuid FOR UPDATE",
                    (RUN_ID,),
                )
                run_row = cur.fetchone()
                if run_row is None:
                    raise ValueError(f"Registered run UUID not found: {RUN_ID}")
                if run_row[1] is not None:
                    raise ValueError(f"Run is already closed: {RUN_ID}")

                show_ids = [row["show_id"] for row in shows]
                look_ids = [row["look_id"] for row in looks]
                presence_ids = [row["presence_id"] for row in presence]

                cur.execute("SELECT count(*) FROM public.shows WHERE show_id = ANY(%s::uuid[])", (show_ids,))
                if cur.fetchone()[0]:
                    raise ValueError("One or more staged show_id values already exist")
                cur.execute("SELECT count(*) FROM public.looks WHERE look_id = ANY(%s::uuid[])", (look_ids,))
                if cur.fetchone()[0]:
                    raise ValueError("One or more staged look_id values already exist")
                cur.execute("SELECT count(*) FROM public.runway_color_presence WHERE presence_id = ANY(%s::uuid[])", (presence_ids,))
                if cur.fetchone()[0]:
                    raise ValueError("One or more staged presence_id values already exist")

                execute_batch(
                    cur,
                    """
                    INSERT INTO public.shows
                        (show_id, source, brand, season, year, collection_type, show_date, ingested_run_id)
                    VALUES (%s::uuid, %s, %s, %s, %s, %s, %s, %s::uuid)
                    """,
                    [
                        (row["show_id"], row["source"], row["brand"], row["season"], int(row["year"]), row["collection_type"], row["show_date"], row["ingested_run_id"])
                        for row in shows
                    ],
                    page_size=100,
                )

                execute_batch(
                    cur,
                    """
                    INSERT INTO public.looks
                        (look_id, show_id, look_number, s3_uri, run_id)
                    VALUES (%s::uuid, %s::uuid, %s, %s, %s::uuid)
                    """,
                    [
                        (row["look_id"], row["show_id"], int(row["look_number"]), row["s3_uri"], row["run_id"])
                        for row in looks
                    ],
                    page_size=200,
                )

                execute_batch(
                    cur,
                    """
                    INSERT INTO public.runway_color_presence
                        (presence_id, show_id, look_id, color_id, source_level,
                         prominence_score, occurrences, run_id, iscc_nbs_number)
                    VALUES (%s::uuid, %s::uuid, %s::uuid, %s::bigint, %s,
                            %s, %s, %s::uuid, %s::smallint)
                    """,
                    [
                        (row["presence_id"], row["show_id"], row["look_id"], int(row["color_id"]), row["source_level"], float(row["prominence_score"]), int(row["occurrences"]), row["run_id"], int(row["iscc_nbs_number"]))
                        for row in presence
                    ],
                    page_size=500,
                )

                cur.execute("SELECT count(*) FROM public.shows WHERE show_id = ANY(%s::uuid[])", (show_ids,))
                show_count = cur.fetchone()[0]
                cur.execute("SELECT count(*) FROM public.looks WHERE look_id = ANY(%s::uuid[])", (look_ids,))
                look_count = cur.fetchone()[0]
                cur.execute("SELECT count(*) FROM public.runway_color_presence WHERE presence_id = ANY(%s::uuid[])", (presence_ids,))
                presence_count = cur.fetchone()[0]
                if (show_count, look_count, presence_count) != (len(shows), len(looks), len(presence)):
                    raise ValueError(f"Post-ingestion counts were {(show_count, look_count, presence_count)}")

                cur.execute(
                    """
                    SELECT count(*)
                    FROM public.runway_color_presence p
                    LEFT JOIN public.shows s ON s.show_id = p.show_id
                    LEFT JOIN public.looks l ON l.look_id = p.look_id
                    WHERE p.presence_id = ANY(%s::uuid[]) AND (s.show_id IS NULL OR l.look_id IS NULL)
                    """,
                    (presence_ids,),
                )
                orphan_count = cur.fetchone()[0]
                if orphan_count:
                    raise ValueError(f"Post-ingestion orphan presence rows: {orphan_count}")

                close_params = {
                    "stage6_ingestion_completed_at": "2026-12-04",
                    "shows_inserted": len(shows),
                    "looks_inserted": len(looks),
                    "runway_color_presence_inserted": len(presence),
                }
                cur.execute(
                    """
                    UPDATE public.runs
                    SET finished_at = NOW(),
                        params_json = params_json || %s::jsonb,
                        notes = COALESCE(notes, '') || ' Stage 6 SS2026 Vogue ingestion completed.'
                    WHERE run_id = %s::uuid
                    """,
                    (json.dumps(close_params), RUN_ID),
                )

                details.extend([
                    f"Inserted shows: {show_count:,}",
                    f"Inserted looks: {look_count:,}",
                    f"Inserted runway color presence rows: {presence_count:,}",
                    "Foreign-key verification: PASS",
                    "Run closeout: completed",
                ])
        write_report("PASS", details)
        print("status=PASS")
        print(f"report={REPORT}")
    except Exception as exc:
        write_report("FAILED — transaction rolled back", details, f"{type(exc).__name__}: {exc}")
        print(f"status=FAILED error={type(exc).__name__}: {exc}")
        print(f"report={REPORT}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
