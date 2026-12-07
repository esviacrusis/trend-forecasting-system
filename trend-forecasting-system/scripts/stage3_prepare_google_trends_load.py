"""Stage 3: prepare an idempotent Google Trends destination load file."""

import csv
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage2output_google_trends_timeseries_nbs_weekly_20261201.csv"
OUTPUT = BASE / "files/stage3output_google_trends_timeseries_load_20261201.csv"
RUN_ID = "749168bd-3761-4e72-b9d0-5ca13c2d6051"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))

    fields = [
        "keyword", "color_id", "date", "interest_index", "geography",
        "time_window", "is_partial", "run_id",
    ]
    output_rows = []
    seen = set()
    for row in rows:
        keyword = row["keyword"].strip().lower()
        key = (keyword, row["date"], row["geography"], row["time_window"], RUN_ID)
        if key in seen:
            raise ValueError(f"Duplicate destination grain: {key}")
        seen.add(key)
        output_rows.append({
            "keyword": keyword,
            "color_id": row["color_id"],
            "date": row["date"],
            "interest_index": row["interest_index"],
            "geography": row["geography"],
            "time_window": row["time_window"],
            "is_partial": row["is_partial"],
            "run_id": RUN_ID,
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(output_rows, key=lambda r: (r["date"], r["keyword"])))

    print(f"WROTE {OUTPUT}")
    print(f"ROWS {len(output_rows)}")
    print(f"RUN_ID {RUN_ID}")
    print(f"DUPLICATE_GRAINS {len(output_rows) - len(seen)}")


if __name__ == "__main__":
    main()
