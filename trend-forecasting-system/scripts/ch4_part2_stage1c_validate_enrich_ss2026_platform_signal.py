"""Validate and enrich the SS2026 platform-signal staging base."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

INPUT = ROOT / "files/ch4_part2_stage1b_ss2026_platform_signal_base_20261204.csv"
OUTPUT = ROOT / "files/ch4_part2_stage1c_ss2026_platform_signal_enriched_20261204.csv"
REPORT = ROOT / "files/ch4_part2_stage1c_ss2026_platform_signal_enriched_20261204.md"
START = "2025-08-01"
END = "2025-12-01"
WINDOW_DAYS = 122

OUTPUT_FIELDS = [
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
    "weighted_engagement",
    "velocity_score",
    "persistence_score",
    "avg_sentiment",
    "lead_lag_index",
    "spike_flag",
    "run_id",
    "metric_version",
]

METRIC_WEIGHTS = {
    "like_count": 1,
    "comment_count": 2,
    "reply_count": 2,
    "repost_count": 3,
    "quote_count": 3,
    "impression_count": 0.01,
    "save_count": 3,
    "share_count": 3,
    "view_count": 0.01,
    "bookmark_count": 3,
    "video_play_count": 0.01,
}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8") as handle:
        base_rows = list(csv.DictReader(handle))
    if not base_rows:
        raise SystemExit("Stage 1B input is empty")

    run_ids = {row["run_id"] for row in base_rows}
    if len(run_ids) != 1:
        raise SystemExit(f"Stage 1B input must contain one run_id; found {run_ids}")
    run_id = next(iter(run_ids))
    base_keys = {(r["platform_id"], r["color_id"], r["time_bucket_start"], r["run_id"]) for r in base_rows}
    if len(base_keys) != len(base_rows):
        raise SystemExit("Stage 1B input contains duplicate natural keys")

    conn = psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM public.runs WHERE run_id = %s::uuid", (run_id,))
            if cur.fetchone() is None:
                raise ValueError(f"Stage 1B run UUID does not exist: {run_id}")

            cur.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = 'social_post_metrics'
                """
            )
            metric_columns = {row[0] for row in cur.fetchall()}
            available_metrics = [name for name in METRIC_WEIGHTS if name in metric_columns]

            metric_select = ",\n".join(
                f"MAX(COALESCE(m.{name}, 0)) AS {name}" for name in available_metrics
            )
            if not metric_select:
                metric_select = "0::numeric AS no_metric_value"
            weighted_terms = " + ".join(
                f"({name} * {weight})" for name, weight in METRIC_WEIGHTS.items() if name in available_metrics
            ) or "0"

            query = f"""
                WITH metric_per_post AS (
                    SELECT m.post_id,
                           {metric_select}
                    FROM public.social_post_metrics m
                    GROUP BY m.post_id
                ), exploded AS (
                    SELECT
                        sp.platform_id,
                        p.name AS platform_name,
                        sp.post_id,
                        sp.created_at::date AS bucket_day,
                        spe.sentiment_score,
                        color_id::bigint AS color_id,
                        ({weighted_terms})::numeric AS weighted_engagement
                    FROM public.social_posts sp
                    JOIN public.platforms p ON p.platform_id = sp.platform_id
                    JOIN public.social_post_extractions spe ON spe.post_id = sp.post_id
                    CROSS JOIN LATERAL unnest(spe.detected_color_ids) AS color_id
                    LEFT JOIN metric_per_post m ON m.post_id = sp.post_id
                    WHERE sp.created_at >= %s::timestamptz
                      AND sp.created_at < %s::timestamptz
                      AND spe.detected_color_ids IS NOT NULL
                      AND cardinality(spe.detected_color_ids) > 0
                )
                SELECT platform_id, platform_name, color_id, bucket_day,
                       COUNT(DISTINCT post_id) AS mention_count,
                       SUM(weighted_engagement) AS weighted_engagement,
                       AVG(sentiment_score) AS avg_sentiment
                FROM exploded
                GROUP BY platform_id, platform_name, color_id, bucket_day
                ORDER BY platform_id, color_id, bucket_day
            """
            cur.execute(query, (START, END))
            metric_rows = cur.fetchall()

            metric_by_key = {}
            for platform_id, platform_name, color_id, day, mention_count, weighted, sentiment in metric_rows:
                key = (str(platform_id), str(color_id), day.isoformat(), run_id)
                metric_by_key[key] = {
                    "weighted_engagement": float(weighted or 0),
                    "avg_sentiment": "" if sentiment is None else f"{float(sentiment):.6f}",
                    "mention_count": str(mention_count),
                }

    finally:
        conn.close()

    enriched = []
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    missing_metric_rows = 0
    for base in base_rows:
        key = (base["platform_id"], base["color_id"], base["time_bucket_start"], base["run_id"])
        metric = metric_by_key.get(key)
        if metric is None:
            missing_metric_rows += 1
            metric = {"weighted_engagement": 0.0, "avg_sentiment": base.get("avg_sentiment", ""), "mention_count": base["mention_count"]}
        row = dict(base)
        row["mention_count"] = metric["mention_count"]
        row["weighted_engagement"] = f"{metric['weighted_engagement']:.6f}"
        row["avg_sentiment"] = metric["avg_sentiment"]
        row["metric_version"] = "platform_signal_mvp_v1"
        groups[(row["platform_id"], row["color_id"])].append(row)

    spike_groups = 0
    for group_rows in groups.values():
        group_rows.sort(key=lambda row: row["time_bucket_start"])
        values = [float(row["weighted_engagement"]) for row in group_rows]
        active_days = sum(int(row["mention_count"]) > 0 for row in group_rows)
        persistence = active_days / WINDOW_DAYS
        first_value = values[0] if values else 0.0
        last_value = values[-1] if values else 0.0
        velocity = clamp((last_value - first_value) / max(first_value, 1.0))
        average_value = sum(values) / len(values) if values else 0.0
        maximum_value = max(values) if values else 0.0
        spike = maximum_value >= 3.0 * average_value and maximum_value > 0
        spike_groups += int(spike)
        for row in group_rows:
            row["persistence_score"] = f"{persistence:.6f}"
            row["velocity_score"] = f"{velocity:.6f}"
            row["lead_lag_index"] = ""
            row["spike_flag"] = "true" if spike else "false"
            enriched.append({field: row.get(field, "") for field in OUTPUT_FIELDS})

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(enriched)

    weighted_count = sum(float(row["weighted_engagement"]) > 0 for row in enriched)
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 1C — SS2026 platform signal validation and enrichment\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
        handle.write("## Status: **COMPLETE — staging output created; publication deferred**\n\n")
        handle.write(f"- Input run UUID: `{run_id}`\n")
        handle.write(f"- Input rows: **{len(base_rows):,}**\n")
        handle.write(f"- Output rows: **{len(enriched):,}**\n")
        handle.write(f"- Platform/color groups: **{len(groups):,}**\n")
        handle.write(f"- Weighted-engagement rows > 0: **{weighted_count:,}**\n")
        handle.write(f"- Rows without a matching metric aggregate: **{missing_metric_rows:,}**\n")
        handle.write(f"- Available metric columns used: **{', '.join(available_metrics) if available_metrics else 'none'}**\n")
        handle.write("- Sentiment policy: preserve source NULLs; do not convert missing sentiment to zero.\n")
        handle.write("- Metric version: `platform_signal_mvp_v1`.\n")
        handle.write("- Persistence: active days divided by 122-day window.\n")
        handle.write("- Velocity: clipped change from first to last weighted-engagement day.\n")
        handle.write(f"- Spike groups: **{spike_groups:,}** using max >= 3 × average.\n")
        handle.write("- Target-table publication: **not performed**.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Stage 1D to perform final load validation and publish the approved rows to `platform_color_signal`.\n")

    print(f"status=PASS rows={len(enriched)} weighted_rows={weighted_count} missing_metric_rows={missing_metric_rows}")
    print(f"output={OUTPUT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
