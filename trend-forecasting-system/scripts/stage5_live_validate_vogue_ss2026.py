"""Read-only live database gate for Chapter 4 Part 2 Stage 5."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from config import Config


SHOWS = ROOT / "files/stage4output_vogue_ss2026_shows_load_20261204.csv"
LOOKS = ROOT / "files/stage4output_vogue_ss2026_looks_load_20261204.csv"
PRESENCE = ROOT / "files/stage4output_vogue_ss2026_runway_color_presence_load_20261204.csv"
REPORT = ROOT / "files/stage5output_ch4_part2_ss2026_vogue_live_database_validation_20261204.md"
RUN_ID = "f412fc8b-1843-438a-8700-6b532689d16a"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    shows = read_csv(SHOWS)
    looks = read_csv(LOOKS)
    presence = read_csv(PRESENCE)
    show_ids = [row["show_id"] for row in shows]
    look_ids = [row["look_id"] for row in looks]
    presence_ids = [row["presence_id"] for row in presence]
    color_ids = [row["color_id"] for row in presence]
    nbs_ids = [row["iscc_nbs_number"] for row in presence]

    failures: list[str] = []
    observations: list[str] = []

    config = Config.from_env()
    try:
        with psycopg2.connect(**config.db_connection_params(), connect_timeout=15) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), current_user")
                database, user = cur.fetchone()
                observations.append(f"Connected to database `{database}` as `{user}`.")

                cur.execute("SELECT EXISTS (SELECT 1 FROM public.runs WHERE run_id = %s)", (RUN_ID,))
                run_exists = cur.fetchone()[0]
                if not run_exists:
                    failures.append(f"Registered run UUID not found: {RUN_ID}")

                cur.execute(
                    """
                    SELECT show_id, source, brand, season, year, collection_type
                    FROM public.shows
                    WHERE source = 'vogue' AND season = 'Spring' AND year = 2026
                    """
                )
                existing_shows = cur.fetchall()
                existing_show_ids = {str(row[0]) for row in existing_shows}
                staged_show_ids = set(show_ids)
                if existing_show_ids & staged_show_ids:
                    failures.append(f"Show IDs already exist: {len(existing_show_ids & staged_show_ids)}")
                staged_show_keys = {(r["source"], r["brand"], r["season"], int(r["year"]), r["collection_type"]) for r in shows}
                existing_show_keys = {(r[1], r[2], r[3], int(r[4]), r[5]) for r in existing_shows}
                if staged_show_keys & existing_show_keys:
                    failures.append(f"Show natural-key conflicts already exist: {len(staged_show_keys & existing_show_keys)}")

                cur.execute("SELECT look_id, show_id, look_number FROM public.looks WHERE look_id = ANY(%s::uuid[])", (look_ids,))
                existing_looks = cur.fetchall()
                if existing_looks:
                    failures.append(f"Look IDs already exist: {len(existing_looks)}")

                cur.execute(
                    """
                    SELECT look_id, show_id, look_number
                    FROM public.looks
                    WHERE show_id = ANY(%s::uuid[]) AND look_number = ANY(%s::integer[])
                    """,
                    (show_ids, [int(row["look_number"]) for row in looks]),
                )
                existing_look_keys = cur.fetchall()
                if existing_look_keys:
                    observations.append(f"Existing show/look natural keys returned: {len(existing_look_keys)}; review if this is a rerun.")

                cur.execute("SELECT presence_id FROM public.runway_color_presence WHERE presence_id = ANY(%s::uuid[])", (presence_ids,))
                existing_presence_ids = cur.fetchall()
                if existing_presence_ids:
                    failures.append(f"Presence IDs already exist: {len(existing_presence_ids)}")

                cur.execute(
                    """
                    SELECT show_id, look_id, color_id, run_id
                    FROM public.runway_color_presence
                    WHERE run_id = %s AND show_id = ANY(%s::uuid[])
                    """,
                    (RUN_ID, show_ids),
                )
                existing_presence_keys = cur.fetchall()
                if existing_presence_keys:
                    observations.append(f"Existing presence natural keys for this run returned: {len(existing_presence_keys)}; review if this is a rerun.")

                cur.execute("SELECT COUNT(*) FROM public.color_canonical WHERE color_id = ANY(%s::bigint[])", (color_ids,))
                canonical_count = cur.fetchone()[0]
                if canonical_count != len(set(color_ids)):
                    failures.append(f"Canonical color references found {canonical_count}; expected {len(set(color_ids))}")

                cur.execute("SELECT COUNT(*) FROM public.iscc_nbs_reference WHERE iscc_nbs_number = ANY(%s::smallint[])", (nbs_ids,))
                nbs_count = cur.fetchone()[0]
                if nbs_count != len(set(nbs_ids)):
                    failures.append(f"NBS reference rows found {nbs_count}; expected {len(set(nbs_ids))}")
    except Exception as exc:
        REPORT.write_text(
            "# Chapter 4 → Part 2 → Stage 5 — Live database validation\n\n"
            "## Status: **BLOCKED**\n\n"
            "The project connection could not be established. No database writes were attempted.\n\n"
            f"Error: `{type(exc).__name__}: {exc}`\n",
            encoding="utf-8",
        )
        print(f"status=BLOCKED error={type(exc).__name__}: {exc}")
        raise SystemExit(2)

    status = "PASS" if not failures else "FAIL"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 5 — Live database validation\n\n")
        handle.write(f"## Status: **{status}**\n\n")
        handle.write("This validation was read-only. No database rows were inserted, updated, or deleted.\n\n")
        handle.write("## Checks\n\n")
        handle.write(f"- Registered run UUID exists: **{'PASS' if run_exists else 'FAIL'}**\n")
        handle.write(f"- Staged show IDs are new: **{'PASS' if not (existing_show_ids & staged_show_ids) else 'FAIL'}**\n")
        handle.write(f"- Staged show natural keys are new: **{'PASS' if not (staged_show_keys & existing_show_keys) else 'FAIL'}**\n")
        handle.write(f"- Staged look IDs are new: **{'PASS' if not existing_looks else 'FAIL'}**\n")
        handle.write(f"- Staged presence IDs are new: **{'PASS' if not existing_presence_ids else 'FAIL'}**\n")
        handle.write(f"- Canonical color references resolve: **{'PASS' if canonical_count == len(set(color_ids)) else 'FAIL'}**\n")
        handle.write(f"- NBS reference values resolve: **{'PASS' if nbs_count == len(set(nbs_ids)) else 'FAIL'}**\n\n")
        handle.write("## Observations\n\n")
        for item in observations:
            handle.write(f"- {item}\n")
        handle.write("\n## Failures\n\n")
        if failures:
            for item in failures:
                handle.write(f"- {item}\n")
        else:
            handle.write("None. Stage 6 may be authorized after human confirmation.\n")

    print(f"status={status} failures={len(failures)}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
