"""Stage 5: prepare the retail outcome-side training/evaluation dataset."""

from __future__ import annotations

import csv
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage4output_retail_feature_linkage_20261202.csv"
OUTPUT = BASE / "files/stage5output_retail_outcome_training_dataset_20261202.csv"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("No linked retail outcomes available")

    fields = [
        "feature_id", "color_id", "canonical_color_name", "season", "year",
        "feature_run_id", "feature_window_start", "feature_window_end",
        "retail_outcome_window_start", "retail_outcome_window_end",
        "retail_adoption_label", "retail_label_status", "retail_adoption_score",
        "retail_observation_count", "retail_product_count", "retail_retailer_count",
        "retail_source_color_term_count", "retail_adoption_status",
        "nbs_mapping_status", "nbs_mapping_confidence", "period_basis",
        "retail_source_stage", "retail_source_file", "outcome_dataset_status",
    ]
    output = []
    seen = set()
    for row in rows:
        feature_id = row["feature_id"]
        if feature_id in seen:
            raise ValueError(f"Duplicate feature ID in retail outcome dataset: {feature_id}")
        seen.add(feature_id)
        output.append({
            "feature_id": feature_id,
            "color_id": row["color_id"],
            "canonical_color_name": row["canonical_color_name"],
            "season": row["season"],
            "year": row["year"],
            "feature_run_id": row["feature_run_id"],
            "feature_window_start": row["feature_window_start"],
            "feature_window_end": row["feature_window_end"],
            "retail_outcome_window_start": row["outcome_window_start"],
            "retail_outcome_window_end": row["outcome_window_end"],
            "retail_adoption_label": row["retail_adoption_label"],
            "retail_label_status": row["retail_label_status"],
            "retail_adoption_score": row["retail_adoption_score"],
            "retail_observation_count": row["retail_observation_count"],
            "retail_product_count": row["retail_product_count"],
            "retail_retailer_count": row["retail_retailer_count"],
            "retail_source_color_term_count": row["retail_source_color_term_count"],
            "retail_adoption_status": row["retail_adoption_status"],
            "nbs_mapping_status": row["nbs_mapping_status"],
            "nbs_mapping_confidence": row["nbs_mapping_confidence"],
            "period_basis": row["period_basis"],
            "retail_source_stage": row["source_stage"],
            "retail_source_file": row["source_file"],
            "outcome_dataset_status": "ready_for_training_evaluation_join",
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)

    print(f"LINKED_INPUT_ROWS {len(rows)}")
    print(f"OUTPUT_ROWS {len(output)}")
    print(f"DISTINCT_FEATURE_IDS {len(seen)}")
    print(f"POSITIVE_LABELS {sum(r['retail_adoption_label'] == '1' for r in output)}")
    print(f"SCORES_POPULATED {sum(bool(r['retail_adoption_score']) for r in output)}")
    print(f"WROTE {OUTPUT}")


if __name__ == "__main__":
    main()
