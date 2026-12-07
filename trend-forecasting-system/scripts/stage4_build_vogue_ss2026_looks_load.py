"""Build the SS2026 Vogue looks load file for Chapter 4 Part 2 Stage 4."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage1output_vogue_ss2026_with_ingestion_run_uuid_20261204.csv"
OUTPUT = ROOT / "files/stage4output_vogue_ss2026_looks_load_20261204.csv"
REPORT = ROOT / "files/stage4output_vogue_ss2026_looks_load_20261204.md"

FIELDS = ["look_id", "show_id", "look_number", "s3_uri", "run_id"]
S3_ROOT = "s3://sake-trend-forecast-capstone-2026/raw/vogue"


def designer_slug(brand: str) -> str:
    value = brand.strip().lower().replace("&", "and")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value


def look_number(row: dict[str, str]) -> int:
    source_post_id = row["source_post_id"]
    match = re.search(r"_(\d+)$", source_post_id)
    if not match:
        raise ValueError(f"Cannot derive look number from source_post_id={source_post_id}")
    parsed = int(match.group(1))
    media_index = int(row["media_index"])
    if parsed != media_index:
        raise ValueError(
            f"Look-number disagreement for {source_post_id}: suffix={parsed}, media_index={media_index}"
        )
    return parsed


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8") as handle:
        source_rows = list(csv.DictReader(handle))

    by_look: dict[str, dict[str, str]] = {}
    for row in source_rows:
        number = look_number(row)
        designer = designer_slug(row["brand"])
        s3_uri = f"{S3_ROOT}/2026/Spring/{designer}/{row['source_post_id']}.jpg"
        current = {
            "look_id": row["look_id"],
            "show_id": row["show_id"],
            "look_number": str(number),
            "s3_uri": s3_uri,
            "run_id": row["run_id"],
        }
        if row["look_id"] in by_look and by_look[row["look_id"]] != current:
            raise ValueError(f"Inconsistent metadata for look_id={row['look_id']}")
        by_look[row["look_id"]] = current

    output_rows = sorted(by_look.values(), key=lambda row: (row["show_id"], int(row["look_number"])))
    if not output_rows:
        raise ValueError("No look rows were produced")
    if any(not row[field] for row in output_rows for field in FIELDS):
        raise ValueError("A required looks load field is blank")
    if len({row["look_id"] for row in output_rows}) != len(output_rows):
        raise ValueError("Duplicate look_id values remain")
    if len({(row["show_id"], row["look_number"]) for row in output_rows}) != len(output_rows):
        raise ValueError("Duplicate show_id/look_number keys remain")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output_rows)

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 4 — SS2026 Vogue looks load\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
        handle.write(f"- Source rows reviewed: **{len(source_rows):,}**\n")
        handle.write(f"- Unique looks produced: **{len(output_rows):,}**\n")
        handle.write("- Look number rule: numeric suffix of `source_post_id`, cross-checked against `media_index`.\n")
        handle.write("- S3 URI rule: `s3://sake-trend-forecast-capstone-2026/raw/vogue/2026/Spring/<designer>/<source_post_id>.jpg`.\n")
        handle.write("- `run_id`: registered SS2026 Vogue ingestion-run UUID.\n")
        handle.write("- Duplicate `(show_id, look_number)` keys: **0**.\n")
        handle.write("- Blank required fields: **0**.\n")
        handle.write("- Database ingestion: **not performed**.\n")

    print(f"source_rows={len(source_rows)} unique_looks={len(output_rows)}")
    print(f"load={OUTPUT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
