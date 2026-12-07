#!/usr/bin/env python3
"""Export the unique unresolved retail color terms from Stage 2."""

import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage2output_retail_nbs_normalized_mapped_20261130.csv"
OUTPUT = ROOT / "files/stage2output_retail_unresolved_color_terms_20261201.csv"


def main() -> None:
    grouped = defaultdict(lambda: {"rows": 0, "source_terms": set(), "retailers": set()})
    with INPUT.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row.get("nbs_mapping_status") != "unmapped_source_term":
                continue
            term = row.get("normalized_color_term", "")
            item = grouped[term]
            item["rows"] += 1
            item["source_terms"].add(row.get("source_color_text", ""))
            item["retailers"].add(row.get("retailer", ""))

    output_rows = []
    for term, item in sorted(grouped.items(), key=lambda pair: (-pair[1]["rows"], pair[0])):
        output_rows.append(
            {
                "normalized_color_term": term,
                "source_color_variants": " | ".join(sorted(item["source_terms"])),
                "row_count": item["rows"],
                "retailer_count": len(item["retailers"]),
                "retailers": " | ".join(sorted(item["retailers"])),
                "nbs_mapping_status": "unmapped_source_term",
                "pantone_review_status": "not_reviewed",
            }
        )

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        fields = list(output_rows[0].keys())
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"Wrote {len(output_rows):,} unresolved normalized terms to {OUTPUT}")


if __name__ == "__main__":
    main()
