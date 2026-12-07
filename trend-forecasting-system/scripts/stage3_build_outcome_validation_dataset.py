"""Stage 3: build the 80-row outcome-validation dataset."""

from __future__ import annotations

import csv
import json
import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import psycopg2

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from config import Config  # noqa: E402


RUN_ID = "bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"
RETAIL_INPUT = BASE / "files/stage5output_retail_outcome_training_dataset_20261202.csv"
OUTPUT = BASE / "files/stage3output_outcome_validation_dataset_20261202.csv"


def stringify(value):
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True)
    if isinstance(value, Decimal):
        return str(value)
    return str(value)


def main() -> None:
    with RETAIL_INPUT.open(newline="", encoding="utf-8-sig") as handle:
        retail_rows = list(csv.DictReader(handle))
    retail_by_feature = {row["feature_id"]: row for row in retail_rows}
    if len(retail_by_feature) != len(retail_rows):
        raise ValueError("Duplicate retail feature IDs in frozen input")

    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM public.engineered_features WHERE run_id = %s::uuid ORDER BY color_id",
                (RUN_ID,),
            )
            feature_rows = cur.fetchall()
            feature_fields = [description.name for description in cur.description]
            cur.execute(
                "SELECT feature_id, editorial_label, label_source, label_method, notes, annotated_at FROM public.editorial_ground_truth"
            )
            editorial_rows = cur.fetchall()
            editorial_fields = [description.name for description in cur.description]
    finally:
        conn.close()

    editorial_by_feature = {
        str(row[0]): dict(zip(editorial_fields, [stringify(value) for value in row]))
        for row in editorial_rows
    }

    outcome_fields = [
        "editorial_label", "editorial_label_source", "editorial_label_method",
        "editorial_annotated_at", "retail_adoption_label", "retail_label_status",
        "retail_adoption_score", "retail_observation_count", "retail_product_count",
        "retail_retailer_count", "retail_source_color_term_count",
        "editorial_outcome_window_start", "editorial_outcome_window_end",
        "retail_outcome_window_start", "retail_outcome_window_end",
        "outcome_coverage_status",
    ]
    output_fields = feature_fields + outcome_fields
    output_rows = []
    coverage_counts = {"both": 0, "editorial_only": 0, "retail_only": 0, "neither": 0}
    for feature_row in feature_rows:
        feature = dict(zip(feature_fields, [stringify(value) for value in feature_row]))
        feature_id = feature["feature_id"]
        editorial = editorial_by_feature.get(feature_id)
        retail = retail_by_feature.get(feature_id)
        has_editorial = editorial is not None
        has_retail = retail is not None
        if has_editorial and has_retail:
            coverage = "both"
        elif has_editorial:
            coverage = "editorial_only"
        elif has_retail:
            coverage = "retail_only"
        else:
            coverage = "neither"
        coverage_counts[coverage] += 1
        output_rows.append({
            **feature,
            "editorial_label": editorial["editorial_label"] if editorial else "",
            "editorial_label_source": editorial["label_source"] if editorial else "",
            "editorial_label_method": editorial["label_method"] if editorial else "",
            "editorial_annotated_at": editorial["annotated_at"] if editorial else "",
            "retail_adoption_label": retail["retail_adoption_label"] if retail else "",
            "retail_label_status": retail["retail_label_status"] if retail else "",
            "retail_adoption_score": retail["retail_adoption_score"] if retail else "",
            "retail_observation_count": retail["retail_observation_count"] if retail else "",
            "retail_product_count": retail["retail_product_count"] if retail else "",
            "retail_retailer_count": retail["retail_retailer_count"] if retail else "",
            "retail_source_color_term_count": retail["retail_source_color_term_count"] if retail else "",
            "editorial_outcome_window_start": "2025-01-01" if editorial else "",
            "editorial_outcome_window_end": "2025-07-31" if editorial else "",
            "retail_outcome_window_start": retail["retail_outcome_window_start"] if retail else "",
            "retail_outcome_window_end": retail["retail_outcome_window_end"] if retail else "",
            "outcome_coverage_status": coverage,
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"FEATURE_ROWS {len(feature_rows)}")
    print(f"EDITORIAL_ROWS {len(editorial_rows)}")
    print(f"RETAIL_ROWS {len(retail_rows)}")
    print(f"COVERAGE {coverage_counts}")
    print(f"WROTE {OUTPUT}")


if __name__ == "__main__":
    main()
