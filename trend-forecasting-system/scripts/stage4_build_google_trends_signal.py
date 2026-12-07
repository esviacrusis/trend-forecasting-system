"""Stage 4: build trends_signal from the validated Google Trends window."""

from __future__ import annotations

import csv
import math
import os
from collections import defaultdict
from datetime import date
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage3output_google_trends_timeseries_load_20261201.csv"
OUTPUT = BASE / "files/stage4output_google_trends_signal_20261201.csv"
START = date(2024, 8, 1)
END = date(2024, 11, 30)


def linear_slope(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    x_mean = (len(values) - 1) / 2
    y_mean = sum(values) / len(values)
    numerator = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(values))
    denominator = sum((i - x_mean) ** 2 for i in range(len(values)))
    return numerator / denominator if denominator else 0.0


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        source_rows = list(csv.DictReader(handle))

    grouped: dict[int, list[dict[str, str]]] = defaultdict(list)
    for row in source_rows:
        grouped[int(row["color_id"])].append(row)

    if not grouped:
        raise ValueError("No Stage 3 Google Trends rows found")

    run_id = os.environ.get("TRENDS_SIGNAL_RUN_ID", "")
    if not run_id:
        raise ValueError("TRENDS_SIGNAL_RUN_ID is required")
    fields = [
        "color_id", "window_start", "window_end", "runway_prominence",
        "social_score", "search_score", "diffusion_speed", "time_to_peak_days",
        "persistence_metric", "confirmation_flag", "run_id", "source_observation_count",
        "formula_version",
    ]
    output_rows = []
    for color_id, rows in sorted(grouped.items()):
        rows = sorted(rows, key=lambda r: r["date"])
        values = [float(r["interest_index"]) for r in rows]
        peak_value = max(values)
        peak_row = next(r for r in rows if float(r["interest_index"]) == peak_value)
        peak_date = date.fromisoformat(peak_row["date"])
        search_score = sum(values) / len(values)
        diffusion_speed = linear_slope(values) / 100.0
        persistence = sum(value > 0 for value in values) / len(values)
        output_rows.append({
            "color_id": str(color_id),
            "window_start": START.isoformat(),
            "window_end": END.isoformat(),
            "runway_prominence": "",
            "social_score": "",
            "search_score": f"{search_score:.6f}",
            "diffusion_speed": f"{diffusion_speed:.6f}",
            "time_to_peak_days": str((peak_date - START).days),
            "persistence_metric": f"{persistence:.6f}",
            "confirmation_flag": "false",
            "run_id": run_id,
            "source_observation_count": str(len(rows)),
            "formula_version": "google_trends_signal_weekly_v1",
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"WROTE {OUTPUT}")
    print(f"ROWS {len(output_rows)}")
    print(f"OBSERVATIONS {len(source_rows)}")
    print(f"COLOR_IDS {sorted(grouped)}")
    print(f"SEARCH_SCORE_RANGE {min(float(r['search_score']) for r in output_rows):.6f} {max(float(r['search_score']) for r in output_rows):.6f}")
    print(f"DIFFUSION_RANGE {min(float(r['diffusion_speed']) for r in output_rows):.6f} {max(float(r['diffusion_speed']) for r in output_rows):.6f}")
    print(f"PERSISTENCE_RANGE {min(float(r['persistence_metric']) for r in output_rows):.6f} {max(float(r['persistence_metric']) for r in output_rows):.6f}")


if __name__ == "__main__":
    main()
