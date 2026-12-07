#!/usr/bin/env python3
"""Add versioned MVP engagement and time-series metrics to Stage 3 base."""

import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_platform_color_signal_engagement_base_20261201.csv"
OUTPUT = ROOT / "files/stage3output_platform_color_signal_metrics_enriched_20261201.csv"
REPORT = ROOT / "files/stage3output_platform_color_signal_metrics_enriched_20261201.md"
WINDOW_DAYS = 122


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit("Stage 3 engagement base is empty")

    groups = defaultdict(list)
    for row in rows:
        groups[(row["platform_id"], row["color_id"])].append(row)

    for group_rows in groups.values():
        group_rows.sort(key=lambda row: row["time_bucket_start"])
        daily_values = [float(row["weighted_engagement"] or 0) for row in group_rows]
        active_days = sum(1 for row in group_rows if int(row["mention_count"] or 0) > 0)
        persistence = active_days / WINDOW_DAYS
        first_value = daily_values[0] if daily_values else 0.0
        last_value = daily_values[-1] if daily_values else 0.0
        velocity = clamp((last_value - first_value) / max(first_value, 1.0))
        average_value = sum(daily_values) / len(daily_values) if daily_values else 0.0
        maximum_value = max(daily_values) if daily_values else 0.0
        spike = maximum_value >= (3.0 * average_value) and maximum_value > 0

        for row in group_rows:
            row["persistence_score"] = f"{persistence:.6f}"
            row["velocity_score"] = f"{velocity:.6f}"
            row["spike_flag"] = "true" if spike else "false"
            row["lead_lag_index"] = ""
            row["staging_stage"] = "3"
            row["staging_status"] = "engagement_timeseries_enriched"

    fields = list(rows[0].keys())
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    weighted_values = [float(row["weighted_engagement"] or 0) for row in rows]
    sentiment_count = sum(bool(row.get("avg_sentiment")) for row in rows)
    spike_count = sum(row["spike_flag"] == "true" for row in rows)
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Platform Color Signal Stage 3 Output — Metrics Enriched\n\n")
        handle.write("**Run ID:** `87a5c879-84f6-4b39-aa0c-3568b94e3f83`  \n")
        handle.write("**Metric version:** `platform_signal_mvp_v1`  \n")
        handle.write("**Database action:** CSV staging only; no rows inserted into `platform_color_signal`.\n\n")
        handle.write("## Metric definitions\n\n")
        handle.write("```text\n")
        handle.write("weighted_engagement = likes + 2*comments + 2*replies + 3*reposts + 3*quotes\n")
        handle.write("                    + 0.01*impressions + 3*saves + 3*shares\n")
        handle.write("                    + 0.01*views + 3*bookmarks + 0.01*video_plays\n")
        handle.write("persistence_score = active_days / 122\n")
        handle.write("velocity_score = clip((last_daily_weighted - first_daily_weighted) / max(first_daily_weighted, 1), 0, 1)\n")
        handle.write("spike_flag = max_daily_weighted >= 3 * average_daily_weighted\n")
        handle.write("```\n\n")
        handle.write("These are MVP heuristics and must be calibrated before production use.\n\n")
        handle.write("## Results\n\n")
        handle.write(f"- Daily platform/color rows: **{len(rows):,}**\n")
        handle.write(f"- Platform/color groups: **{len(groups):,}**\n")
        handle.write(f"- Weighted-engagement rows populated: **{sum(v > 0 for v in weighted_values):,}**\n")
        handle.write(f"- Sentiment rows populated: **{sentiment_count:,}**\n")
        handle.write(f"- Spike-flag rows: **{spike_count:,}**\n")
        handle.write("- `lead_lag_index`: **not calculated; no governed runway comparison rule**\n\n")
        handle.write("## Limitations\n\n")
        handle.write("- Sentiment remains NULL because source sentiment scores are unavailable.\n")
        handle.write("- Velocity and persistence use transparent MVP heuristics and require calibration.\n")
        handle.write("- Publication remains deferred until Stage 4 validation confirms the unique grain, run lineage, metric coverage, and missingness policy.\n")


if __name__ == "__main__":
    main()
