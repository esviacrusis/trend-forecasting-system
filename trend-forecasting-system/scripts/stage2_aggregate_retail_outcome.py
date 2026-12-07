"""Stage 2: aggregate and reconcile the validated retail outcome package."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
PUBLISH_INPUT = BASE / "files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv"
ROW_INPUT = BASE / "files/stage3output_retail_nbs_temporal_validation_20261201.csv"
AGG_OUTPUT = BASE / "files/stage2output_retail_adoption_aggregated_20261202.csv"
RECON_OUTPUT = BASE / "files/stage2output_retail_adoption_source_reconciliation_20261202.csv"


def main() -> None:
    with PUBLISH_INPUT.open(newline="", encoding="utf-8-sig") as handle:
        publish_rows = list(csv.DictReader(handle))
    with ROW_INPUT.open(newline="", encoding="utf-8-sig") as handle:
        row_rows = list(csv.DictReader(handle))

    mapped_rows = [row for row in row_rows if row["iscc_nbs_number"]]
    row_counts = defaultdict(int)
    row_retailers = defaultdict(set)
    row_products = defaultdict(set)
    for row in mapped_rows:
        nbs = row["iscc_nbs_number"]
        row_counts[nbs] += 1
        row_retailers[nbs].add(row["retailer"])
        if row["product_id"]:
            row_products[nbs].add(row["product_id"])

    aggregate_fields = [
        "color_id", "canonical_color_name", "season", "year",
        "outcome_window_start", "outcome_window_end", "period_basis",
        "retail_observation_count", "retail_product_count", "retail_retailer_count",
        "retail_source_color_term_count", "retail_adoption_status",
        "retail_adoption_label_candidate", "retail_adoption_score",
        "nbs_mapping_status", "nbs_mapping_confidence", "nbs_reference_version",
        "mapping_basis", "source_stage", "source_file", "product_count_status",
    ]
    aggregates = []
    for row in sorted(publish_rows, key=lambda r: int(r["iscc_nbs_number"])):
        nbs = row["iscc_nbs_number"]
        aggregates.append({
            "color_id": nbs,
            "canonical_color_name": row["iscc_nbs_level3"],
            "season": "Spring",
            "year": row["year"],
            "outcome_window_start": row["declared_observation_start_date"],
            "outcome_window_end": row["declared_observation_end_date"],
            "period_basis": row["period_basis"],
            "retail_observation_count": row["retail_color_observation_count"],
            "retail_product_count": row["retail_product_count"],
            "retail_retailer_count": row["retail_retailer_count"],
            "retail_source_color_term_count": row["retail_source_color_term_count"],
            "retail_adoption_status": row["retail_adoption_status"],
            "retail_adoption_label_candidate": "",
            "retail_adoption_score": "",
            "nbs_mapping_status": row["nbs_mapping_status"],
            "nbs_mapping_confidence": row["nbs_mapping_confidence"],
            "nbs_reference_version": row["nbs_reference_version"],
            "mapping_basis": row["mapping_basis"],
            "source_stage": row["staging_stage"],
            "source_file": PUBLISH_INPUT.name,
            "product_count_status": "missing_in_publish_aggregate" if not row["retail_product_count"] else "present",
        })

    with AGG_OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=aggregate_fields)
        writer.writeheader()
        writer.writerows(aggregates)

    recon_fields = [
        "color_id", "stage4_aggregate_observations", "stage4_retailer_count",
        "stage3_mapped_rows", "stage3_distinct_products", "stage3_retailer_count",
        "population_reconciliation_status", "notes",
    ]
    stage4_by_nbs = {row["iscc_nbs_number"]: row for row in publish_rows}
    all_ids = sorted(set(stage4_by_nbs) | set(row_counts), key=int)
    recon_rows = []
    for nbs in all_ids:
        s4 = stage4_by_nbs.get(nbs)
        s3_rows = row_counts.get(nbs, 0)
        if s4 and s3_rows:
            status = "present_in_both_sources"
            note = "Counts differ because Stage 3 and Stage 4 populations are not equivalent."
        elif s4:
            status = "stage4_only"
            note = "Present in publish aggregate but absent from Stage 3 mapped subset."
        else:
            status = "stage3_only"
            note = "Present in Stage 3 mapped subset but absent from Stage 4 publish aggregate."
        recon_rows.append({
            "color_id": nbs,
            "stage4_aggregate_observations": s4["retail_color_observation_count"] if s4 else "",
            "stage4_retailer_count": s4["retail_retailer_count"] if s4 else "",
            "stage3_mapped_rows": str(s3_rows) if s3_rows else "",
            "stage3_distinct_products": str(len(row_products.get(nbs, set()))) if s3_rows else "",
            "stage3_retailer_count": str(len(row_retailers.get(nbs, set()))) if s3_rows else "",
            "population_reconciliation_status": status,
            "notes": note,
        })
    with RECON_OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=recon_fields)
        writer.writeheader()
        writer.writerows(recon_rows)

    print(f"PUBLISH_AGGREGATE_ROWS {len(publish_rows)}")
    print(f"STAGE3_MAPPED_ROWS {len(mapped_rows)}")
    print(f"AGGREGATED_ROWS {len(aggregates)}")
    print(f"RECONCILIATION_IDS {len(recon_rows)}")
    print(f"OBSERVATION_TOTAL {sum(int(r['retail_observation_count']) for r in aggregates)}")
    print(f"WROTE {AGG_OUTPUT}")
    print(f"WROTE {RECON_OUTPUT}")


if __name__ == "__main__":
    main()
