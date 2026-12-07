#!/usr/bin/env python3
"""Publish Stage 4 aggregates from the Pantone-assisted Stage 3 output."""

import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_retail_pantone_nbs_temporal_validation_20261201.csv"
OUTPUT = ROOT / "files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv"
UNRESOLVED = ROOT / "files/stage4output_retail_pantone_nbs_unresolved_review_20261201.csv"
REPORT = ROOT / "files/stage4output_retail_pantone_nbs_validated_publish_20261201.md"


def split_pipe(value: str):
    return {item.strip() for item in (value or "").split("|") if item.strip()}


def main() -> None:
    if not INPUT.exists():
        raise SystemExit(f"Missing input: {INPUT}")

    aggregates = defaultdict(lambda: {
        "level1": "",
        "level2": "",
        "level3": "",
        "rows": 0,
        "terms": set(),
        "retailers": set(),
    })
    unresolved = []
    input_terms = 0
    accepted_terms = 0
    with INPUT.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            input_terms += 1
            if row.get("nbs_validation_status") != "accepted_single_nbs_candidate":
                unresolved.append(
                    {
                        "normalized_color_term": row.get("normalized_color_term", ""),
                        "source_color_variants": row.get("source_color_variants", ""),
                        "row_count": row.get("row_count", "0"),
                        "retailer_count": row.get("retailer_count", "0"),
                        "retailers": row.get("retailers", ""),
                        "candidate_nbs_ids": row.get("candidate_nbs_ids", ""),
                        "nbs_mapping_status": row.get("nbs_mapping_status", ""),
                        "nbs_validation_status": row.get("nbs_validation_status", ""),
                        "pantone_review_status": row.get("pantone_review_status", ""),
                        "review_reason": "not_single_validated_nbs_candidate",
                    }
                )
                continue
            accepted_terms += 1
            nbs = row["accepted_iscc_nbs_number"]
            item = aggregates[nbs]
            item["level1"] = row.get("accepted_iscc_nbs_level1", "")
            item["level2"] = row.get("accepted_iscc_nbs_level2", "")
            item["level3"] = row.get("accepted_iscc_nbs_level3", "")
            item["rows"] += int(row.get("row_count", "0"))
            item["terms"].add(row.get("normalized_color_term", ""))
            item["retailers"].update(split_pipe(row.get("retailers", "")))

    published = []
    for nbs, item in sorted(aggregates.items(), key=lambda pair: int(pair[0])):
        published.append(
            {
                "iscc_nbs_number": nbs,
                "iscc_nbs_level1": item["level1"],
                "iscc_nbs_level2": item["level2"],
                "iscc_nbs_level3": item["level3"],
                "season": "SS",
                "year": "2025",
                "declared_observation_start_date": "2025-01-01",
                "declared_observation_end_date": "2025-07-31",
                "period_basis": "source_declared_ss2025",
                "retail_color_observation_count": item["rows"],
                "retail_product_count": "",
                "retail_retailer_count": len(item["retailers"]),
                "retail_source_color_term_count": len(item["terms"]),
                "retail_adoption_status": "observed_in_validated_source",
                "nbs_mapping_status": "validated_pantone_assisted_single_candidate",
                "nbs_mapping_confidence": "1.0_candidate_validated",
                "nbs_reference_version": "from_color_canonical",
                "mapping_basis": "pantone_assisted_nbs_crosswalk",
                "staging_stage": "4",
                "staging_status": "validated_published_projection",
            }
        )

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(published[0].keys()))
        writer.writeheader()
        writer.writerows(published)
    with UNRESOLVED.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(unresolved[0].keys()))
        writer.writeheader()
        writer.writerows(unresolved)

    accepted_rows = sum(int(row["retail_color_observation_count"]) for row in published)
    unresolved_rows = sum(int(row["row_count"]) for row in unresolved)
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Retail Stage 4 Output — Pantone-Assisted Validated NBS Dataset\n\n")
        handle.write("**Database action:** CSV publication only; no database ingestion.\n\n")
        handle.write(f"- Stage 3 input terms: **{input_terms:,}**\n")
        handle.write(f"- Accepted single-candidate terms: **{accepted_terms:,}**\n")
        handle.write(f"- Published NBS/SS2025 grains: **{len(published):,}**\n")
        handle.write(f"- Accepted retail color observations: **{accepted_rows:,}**\n")
        handle.write(f"- Unresolved terms retained for review: **{len(unresolved):,}**\n")
        handle.write(f"- Unresolved retail color observations: **{unresolved_rows:,}**\n")
        handle.write("- Aggregate key: `iscc_nbs_number + season + year`\n")
        handle.write("- Declared observation period: **2025-01-01 through 2025-07-31**\n\n")
        handle.write("The `retail_product_count` field is blank because the revised Pantone crosswalk is term-level and does not retain product IDs. Product-level counts remain available in the earlier row-level Stage 2/3 outputs.\n")


if __name__ == "__main__":
    main()
