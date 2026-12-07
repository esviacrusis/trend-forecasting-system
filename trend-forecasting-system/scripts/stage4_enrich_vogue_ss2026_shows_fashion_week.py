"""Add fashion-week metadata to the SS2026 Vogue show staging crosswalk.

The enriched file is for staging/audit. The schema-safe database load file is
kept separate because fashion_week is not confirmed as a shows-table column.
"""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage4output_vogue_ss2026_shows_load_20261204.csv"
OUTPUT = ROOT / "files/stage4output_vogue_ss2026_shows_enriched_staging_20261204.csv"
REPORT = ROOT / "files/stage4output_vogue_ss2026_shows_fashion_week_20261204.md"


def fashion_week(city: str, show_date: str) -> str:
    city_key = city.strip().lower()
    if show_date.startswith("2025-06"):
        return "Paris presentation — June 2025"
    if city_key == "new york":
        return "New York Fashion Week"
    if city_key == "london":
        return "London Fashion Week"
    if city_key == "milan":
        return "Milan Fashion Week"
    if city_key == "paris":
        return "Paris Fashion Week"
    if city_key in {"versailles, france", "versailles"}:
        return "Paris presentation — June 2025"
    raise ValueError(f"No approved fashion-week mapping for city={city!r}, date={show_date!r}")


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    # The staging source contains the city/date enrichment applied earlier.
    source_path = ROOT / "files/stage1output_vogue_ss2026_show_look_ids_with_show_dates_20261204.csv"
    with source_path.open(newline="", encoding="utf-8") as handle:
        source_rows = list(csv.DictReader(handle))
    city_by_show = {row["show_id"]: row["show_city"] for row in source_rows}

    for row in rows:
        city = city_by_show.get(row["show_id"])
        if not city:
            raise ValueError(f"Missing show city for {row['show_id']}")
        row["show_city"] = city
        row["fashion_week"] = fashion_week(city, row["show_date"])
        row["fashion_week_source"] = "user-provided SS2026 show-date/city reference (2026-12-04)"

    fields = list(rows[0].keys())
    # Keep the metadata fields together after show_date.
    fields.remove("show_city") if "show_city" in fields else None
    fields.remove("fashion_week") if "fashion_week" in fields else None
    fields.remove("fashion_week_source") if "fashion_week_source" in fields else None
    insert_at = fields.index("show_date") + 1
    fields[insert_at:insert_at] = ["show_city", "fashion_week", "fashion_week_source"]

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# SS2026 Vogue fashion-week enrichment\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
        handle.write(f"- Show rows enriched: **{len(rows):,}**\n")
        handle.write("- New York → New York Fashion Week\n")
        handle.write("- London → London Fashion Week\n")
        handle.write("- Milan → Milan Fashion Week\n")
        handle.write("- Paris → Paris Fashion Week\n")
        handle.write("- Versailles, France → Paris presentation — June 2025\n\n")
        handle.write("This is a staging/audit enrichment. The schema-safe `shows` load file remains unchanged because `fashion_week` is not confirmed as a database column.\n")

    print(f"enriched_show_rows={len(rows)}")
    print(f"output={OUTPUT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
