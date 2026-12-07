"""Build the SS2026 NBS-aligned platform-signal staging base.

This stage registers lineage in ``runs`` and writes a CSV only. It does not
insert into ``platform_color_signal``. Metric enrichment and publication are
later substages.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

OUTPUT = ROOT / "files/ch4_part2_stage1b_ss2026_platform_signal_base_20261204.csv"
REPORT = ROOT / "files/ch4_part2_stage1b_ss2026_platform_signal_base_20261204.md"
START = "2025-08-01"
END = "2025-12-01"

FIELDS = [
    "platform_id",
    "platform_name",
    "color_id",
    "iscc_nbs_number",
    "iscc_nbs_level1",
    "iscc_nbs_level2",
    "iscc_nbs_level3",
    "nbs_mapping_status",
    "nbs_mapping_version",
    "nbs_reference_version",
    "time_bucket_start",
    "time_bucket_end",
    "mention_count",
    "avg_sentiment",
    "source_observation_count",
    "run_id",
]


def main() -> None:
    conn = psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15)
    run_id = None
    rows: list[dict[str, str]] = []
    try:
        with conn:
            with conn.cursor() as cur:
                params = {
                    "stage": "Chapter 4 Part 2 Stage 1B",
                    "season": "SS2026",
                    "database_season": "Spring",
                    "year": 2026,
                    "window_start": START,
                    "window_end_exclusive": END,
                    "source_tables": ["social_posts", "social_post_extractions", "platforms", "color_canonical"],
                    "target_table": "platform_color_signal",
                    "database_action": "staging base only; no target-table publication",
                }
                cur.execute(
                    """
                    INSERT INTO public.runs (pipeline_name, params_json, notes)
                    VALUES (%s, %s::jsonb, %s)
                    RETURNING run_id
                    """,
                    (
                        "platform_color_signal_ss2026_stage1b",
                        json.dumps(params),
                        "SS2026 NBS-aligned platform signal staging base; publication deferred.",
                    ),
                )
                run_id = str(cur.fetchone()[0])

                cur.execute(
                    """
                    WITH exploded AS (
                        SELECT
                            sp.platform_id,
                            p.name AS platform_name,
                            sp.post_id,
                            sp.created_at::date AS bucket_day,
                            spe.sentiment_score,
                            color_id::bigint AS color_id
                        FROM public.social_posts sp
                        JOIN public.platforms p
                          ON p.platform_id = sp.platform_id
                        JOIN public.social_post_extractions spe
                          ON spe.post_id = sp.post_id
                        CROSS JOIN LATERAL unnest(spe.detected_color_ids) AS color_id
                        WHERE sp.created_at >= %s::timestamptz
                          AND sp.created_at < %s::timestamptz
                          AND spe.detected_color_ids IS NOT NULL
                          AND cardinality(spe.detected_color_ids) > 0
                    )
                    SELECT
                        e.platform_id,
                        e.platform_name,
                        e.color_id,
                        c.iscc_nbs_number,
                        c.iscc_nbs_level1,
                        c.iscc_nbs_level2,
                        c.iscc_nbs_level3,
                        'mapped' AS nbs_mapping_status,
                        c.nbs_mapping_version,
                        c.nbs_reference_version,
                        e.bucket_day AS time_bucket_start,
                        e.bucket_day AS time_bucket_end,
                        COUNT(DISTINCT e.post_id) AS mention_count,
                        AVG(e.sentiment_score) AS avg_sentiment,
                        COUNT(DISTINCT e.post_id) AS source_observation_count
                    FROM exploded e
                    JOIN public.color_canonical c
                      ON c.color_id = e.color_id
                    GROUP BY
                        e.platform_id, e.platform_name, e.color_id,
                        c.iscc_nbs_number, c.iscc_nbs_level1, c.iscc_nbs_level2,
                        c.iscc_nbs_level3, c.nbs_mapping_version,
                        c.nbs_reference_version, e.bucket_day
                    ORDER BY e.platform_id, e.color_id, e.bucket_day
                    """,
                    (START, END),
                )
                columns = [description[0] for description in cur.description]
                for result in cur.fetchall():
                    row = dict(zip(columns, result))
                    for field in ["time_bucket_start", "time_bucket_end"]:
                        row[field] = row[field].isoformat()
                    row["avg_sentiment"] = "" if row["avg_sentiment"] is None else f"{float(row['avg_sentiment']):.6f}"
                    for field in ["platform_id", "color_id", "iscc_nbs_number", "mention_count", "source_observation_count"]:
                        row[field] = str(row[field])
                    for field in ["iscc_nbs_level1", "iscc_nbs_level2", "iscc_nbs_level3", "nbs_mapping_version", "nbs_reference_version"]:
                        row[field] = row[field] or ""
                    row["run_id"] = run_id
                    rows.append({field: row.get(field, "") for field in FIELDS})

                duplicate_keys = len(rows) - len({(r["platform_id"], r["color_id"], r["time_bucket_start"], r["run_id"]) for r in rows})
                if duplicate_keys:
                    raise ValueError(f"Duplicate Stage 1B natural keys: {duplicate_keys}")

                cur.execute(
                    """
                    UPDATE public.runs
                    SET params_json = params_json || %s::jsonb,
                        notes = notes || ' Stage 1B staging base generated; target publication deferred.'
                    WHERE run_id = %s::uuid
                    """,
                    (json.dumps({"staging_rows": len(rows), "distinct_colors": len({r["color_id"] for r in rows})}), run_id),
                )

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        with REPORT.open("w", encoding="utf-8") as handle:
            handle.write("# Chapter 4 → Part 2 → Stage 1B — SS2026 platform signal staging base\n\n")
            handle.write(f"Execution date: {datetime.now(timezone.utc).astimezone().date().isoformat()}\n")
            handle.write(f"- Status: **COMPLETE — staging base created**\n")
            handle.write(f"- Registered staging run UUID: `{run_id}`\n")
            handle.write(f"- Window: **{START} through 2025-11-30**\n")
            handle.write(f"- Daily platform/color rows: **{len(rows):,}**\n")
            handle.write(f"- Distinct canonical colors: **{len({r['color_id'] for r in rows}):,}**\n")
            handle.write(f"- Platforms represented: **{len({r['platform_id'] for r in rows}):,}**\n")
            handle.write(f"- NBS-mapped rows: **{sum(bool(r['iscc_nbs_number']) for r in rows):,}**\n")
            handle.write("- `avg_sentiment`: retained as NULL where source sentiment is unavailable.\n")
            handle.write("- Engagement/time-series metrics: deferred to the next sub-stage.\n")
            handle.write("- Target-table publication: **not performed**.\n\n")
            handle.write("## Next action\n\n")
            handle.write("Proceed to Stage 1C to validate this staging base, add the approved engagement/time-series metrics, and prepare the publication load file.\n")
        print(f"status=PASS rows={len(rows)} run_id={run_id}")
        print(f"output={OUTPUT}")
        print(f"report={REPORT}")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
