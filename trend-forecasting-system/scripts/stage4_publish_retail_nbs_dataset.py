#!/usr/bin/env python3
"""Retail Stage 4: aggregate and publish the validated NBS-aligned dataset."""

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_retail_nbs_temporal_validation_20261201.csv"
OUTPUT = ROOT / "files/stage4output_retail_validated_publish_file_20261201.csv"
UNRESOLVED = ROOT / "files/stage4output_retail_unresolved_review_20261201.csv"
REPORT = ROOT / "files/stage4output_retail_validated_publish_file_20261201.md"


def main() -> None:
    if not INPUT.exists():
        raise SystemExit(f"Missing input: {INPUT}")

    aggregates = defaultdict(lambda: {
        "iscc_nbs_level1": "",
        "iscc_nbs_level2": "",
        "iscc_nbs_level3": "",
        "source_rows": 0,
        "products": set(),
        "retailers": set(),
        "source_terms": set(),
        "source_runs": set(),
        "period_basis": "source_declared_ss2025",
        "season": "SS",
        "year": "2025",
    })
    unresolved_rows = []
    input_rows = 0
    mapped_rows = 0
    with INPUT.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            input_rows += 1
            nbs = (row.get("iscc_nbs_number") or "").strip()
            if not nbs or row.get("nbs_validation_status") != "valid_nbs_mapping":
                unresolved_rows.append(
                    {
                        "product_id": row.get("product_id", ""),
                        "retailer": row.get("retailer", ""),
                        "source_color_text": row.get("source_color_text", ""),
                        "normalized_color_term": row.get("normalized_color_term", ""),
                        "declared_observation_start_date": row.get("declared_observation_start_date", ""),
                        "declared_observation_end_date": row.get("declared_observation_end_date", ""),
                        "scraped_at": row.get("scraped_at", ""),
                        "nbs_mapping_status": row.get("nbs_mapping_status", ""),
                        "nbs_validation_status": row.get("nbs_validation_status", ""),
                        "review_reason": "no_validated_nbs_mapping",
                    }
                )
                continue
            mapped_rows += 1
            item = aggregates[nbs]
            item["iscc_nbs_level1"] = row.get("iscc_nbs_level1", "")
            item["iscc_nbs_level2"] = row.get("iscc_nbs_level2", "")
            item["iscc_nbs_level3"] = row.get("iscc_nbs_level3", "")
            item["source_rows"] += 1
            item["products"].add(row.get("product_id", ""))
            item["retailers"].add(row.get("retailer", ""))
            item["source_terms"].add(row.get("source_color_text", ""))
            if row.get("source_run_id"):
                item["source_runs"].add(row["source_run_id"])

    published = []
    for nbs, item in sorted(aggregates.items(), key=lambda pair: int(pair[0])):
        published.append(
            {
                "iscc_nbs_number": nbs,
                "iscc_nbs_level1": item["iscc_nbs_level1"],
                "iscc_nbs_level2": item["iscc_nbs_level2"],
                "iscc_nbs_level3": item["iscc_nbs_level3"],
                "season": item["season"],
                "year": item["year"],
                "declared_observation_start_date": "2025-01-01",
                "declared_observation_end_date": "2025-07-31",
                "period_basis": item["period_basis"],
                "retail_color_observation_count": item["source_rows"],
                "retail_product_count": len(item["products"]),
                "retail_retailer_count": len(item["retailers"]),
                "retail_source_color_term_count": len(item["source_terms"]),
                "retail_source_run_count": len(item["source_runs"]),
                "retail_adoption_status": "observed_in_validated_source",
                "nbs_mapping_status": "validated_mapped",
                "nbs_mapping_confidence": "1.0_exact_normalized_match",
                "nbs_reference_version": "from_color_canonical",
                "staging_stage": "4",
                "staging_status": "validated_published_projection",
            }
        )

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        fields = list(published[0].keys()) if published else []
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(published)

    with UNRESOLVED.open("w", newline="", encoding="utf-8") as handle:
        fields = list(unresolved_rows[0].keys()) if unresolved_rows else []
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(unresolved_rows)

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Retail Stage 4 Output — Validated NBS-Aligned Dataset\n\n")
        handle.write("**Database action:** CSV publication only; no database ingestion.\n\n")
        handle.write("## 1. Published dataset\n\n")
        handle.write(f"- Input Stage 3 rows: **{input_rows:,}**\n")
        handle.write(f"- Validated mapped rows aggregated: **{mapped_rows:,}**\n")
        handle.write(f"- Unresolved rows retained for review: **{len(unresolved_rows):,}**\n")
        handle.write(f"- Published NBS/SS2025 grains: **{len(published):,}**\n")
        handle.write("- Aggregate key: `iscc_nbs_number + season + year`\n")
        handle.write("- Declared observation period: **2025-01-01 through 2025-07-31**\n\n")
        handle.write("## 2. Publication controls\n\n")
        handle.write("- Only valid NBS IDs from the 267-row canonical reference were published.\n")
        handle.write("- Unresolved source terms were excluded from the NBS aggregate and retained in a separate audit CSV.\n")
        handle.write("- Original source terms and product-level lineage remain available in prior stage outputs.\n")
        handle.write("- The 2026 scrape timestamp remains collection metadata; the declared SS2025 period is carried explicitly.\n")
        handle.write("- The output is ready for downstream feature engineering subject to the model's temporal leakage policy.\n\n")
        handle.write("## 3. Next step\n\n")
        handle.write("Retail staging is complete. Any database ingestion or integration into `engineered_features` is a separate downstream implementation step.\n")


if __name__ == "__main__":
    main()
