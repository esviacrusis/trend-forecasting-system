"""Create the SS2024 editorial manual Pantone/NBS mapping worksheet."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_ss2024_editorial_nbs_mapping_20261202.csv"
OUTPUT = ROOT / "files/stage3output_ss2024_editorial_manual_pantone_nbs_mapping_20261202.csv"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    output_rows = []
    for row in rows:
        output_rows.append({
            "article_observation_id": row["article_observation_id"],
            "source_row_number": row["source_row_number"],
            "season": row["season"],
            "year": row["year"],
            "publication": row["publication"],
            "publication_date": row["publication_date"],
            "date_verified": row["date_verified"],
            "article_title": row["article_title"],
            "article_url": row["article_url"],
            "raw_color_term": row["raw_color_term"],
            "normalized_color_term": row["normalized_color_term"],
            "outcome_window_start": row["outcome_window_start"],
            "outcome_window_end": row["outcome_window_end"],
            "current_nbs_candidate_numbers_reference": row["nbs_candidate_numbers"],
            "current_nbs_candidate_names_reference": row["nbs_candidate_names"],
            "pantone_equivalent": "",
            "pantone_mapping_status": "",
            "pantone_reference_url": "",
            "nbs_equivalent_number": "",
            "nbs_equivalent_name": "",
            "nbs_level1": "",
            "nbs_level2": "",
            "nbs_level3": "",
            "nbs_mapping_status": "",
            "nbs_mapping_confidence": "",
            "nbs_mapping_method": "",
            "nbs_reference_version": "NBS-SP-440",
            "nbs_mapping_version": "",
            "evidence_note": "",
        })
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]))
        writer.writeheader(); writer.writerows(output_rows)
    print(f"WROTE {OUTPUT}")
    print(f"ROWS {len(output_rows)}")


if __name__ == "__main__":
    main()
