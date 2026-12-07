"""Stage 5: prepare the final confirmed-positive editorial load file."""

from __future__ import annotations

import csv
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv"
OUTPUT = BASE / "files/stage5output_editorial_ground_truth_load_20261201.csv"
RUN_ID = "bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))

    if not rows:
        raise ValueError("No linked editorial candidates available")

    fields = [
        "feature_id", "editorial_label", "label_source", "label_method",
        "notes", "annotated_at",
    ]
    output_rows = []
    feature_ids = set()
    for row in rows:
        feature_id = row["feature_id"]
        if not feature_id or feature_id in feature_ids:
            raise ValueError(f"Missing or duplicate feature_id: {feature_id}")
        feature_ids.add(feature_id)
        notes = (
            f"Confirmed editorial positive; color_id={row['color_id']}; "
            f"canonical_name={row['canonical_color_name']}; "
            f"article_observations={row['observation_count']}; "
            f"unique_articles={row['unique_article_count']}; "
            f"publications={row['publications']}; "
            f"raw_terms={row['raw_color_terms']}; "
            f"outcome_window={row['outcome_window_start']} to {row['outcome_window_end']}; "
            f"forecast_cutoff={row['forecast_cutoff']}; "
            f"feature_run_id={RUN_ID}; "
            f"source_file={row['source_file']}; "
            f"source_urls={row['source_article_urls']}"
        )
        output_rows.append({
            "feature_id": feature_id,
            "editorial_label": "1",
            "label_source": "Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx",
            "label_method": "confirmed_editorial_positive_nbs_validated_ss2025",
            "notes": notes,
            # Leave blank so the destination default assigns the ingestion time.
            "annotated_at": "",
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"LINKED_INPUT_ROWS {len(rows)}")
    print(f"LOAD_ROWS {len(output_rows)}")
    print(f"LABEL_VALUES {sorted({row['editorial_label'] for row in output_rows})}")
    print(f"DUPLICATE_FEATURE_IDS {len(output_rows) - len(feature_ids)}")
    print(f"WROTE {OUTPUT}")


if __name__ == "__main__":
    main()
