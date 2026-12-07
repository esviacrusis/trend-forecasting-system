"""Build the schema-safe SS2026 Vogue shows load file."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage1output_vogue_ss2026_with_ingestion_run_uuid_20261204.csv"
OUTPUT = ROOT / "files/stage4output_vogue_ss2026_shows_load_20261204.csv"
REPORT = ROOT / "files/stage4output_vogue_ss2026_shows_load_20261204.md"

FIELDS = [
    "show_id",
    "source",
    "brand",
    "season",
    "year",
    "collection_type",
    "show_date",
    "ingested_run_id",
]


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    by_show: dict[str, dict[str, str]] = {}
    for row in rows:
        show_id = row["show_id"]
        current = {
            "show_id": show_id,
            "source": "vogue",
            "brand": row["brand"],
            "season": "Spring",
            "year": "2026",
            "collection_type": "ready-to-wear",
            "show_date": row["show_date"],
            "ingested_run_id": row["ingested_run_id"],
        }
        if show_id in by_show and by_show[show_id] != current:
            raise ValueError(f"Inconsistent show metadata for {show_id}")
        by_show[show_id] = current

    output_rows = sorted(by_show.values(), key=lambda row: row["brand"])
    required = ["show_id", "source", "brand", "season", "year", "show_date", "ingested_run_id"]
    missing = [row["brand"] for row in output_rows if any(not row[field] for field in required)]
    if missing:
        raise ValueError(f"Blank required show fields for: {missing}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output_rows)

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 4 — SS2026 Vogue shows load\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
        handle.write(f"- Source rows reviewed: **{len(rows):,}**\n")
        handle.write(f"- Show rows produced: **{len(output_rows):,}**\n")
        handle.write("- `source`: **vogue** for every row.\n")
        handle.write("- Database season: **Spring**; source season is preserved as SS2026 in the source files and run metadata.\n")
        handle.write("- `collection_type`: **ready-to-wear**, based on the supplied Vogue Runway URLs.\n")
        handle.write("- `ingested_run_id`: registered UUID from the manual Vogue ingestion run.\n")
        handle.write("- No rows were inserted into `shows`.\n")

    print(f"source_rows={len(rows)} shows={len(output_rows)}")
    print(f"load={OUTPUT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
