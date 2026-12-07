#!/usr/bin/env python3
"""Prepare the final platform_color_signal load projection from Stage 3."""

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_platform_color_signal_metrics_enriched_20261201.csv"
OUTPUT = ROOT / "files/stage4input_platform_color_signal_load_20261201.csv"

FIELDS = [
    "platform_id",
    "color_id",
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
]


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    with OUTPUT.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in FIELDS})
    print(f"Prepared {len(rows):,} rows for platform_color_signal load")


if __name__ == "__main__":
    main()
