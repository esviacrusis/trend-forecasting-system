"""Stage 2: normalize eligible editorial article/color observations."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage1output_editorial_ground_truth_nbs_validation_20261201.csv"
OUTPUT = BASE / "files/stage2output_editorial_ground_truth_article_observations_20261201.csv"
REVIEW = BASE / "files/stage2output_editorial_ground_truth_scope_review_20261201.csv"


def stable_id(*values: str) -> str:
    payload = "|".join(values).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:24]


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))

    eligible = [row for row in rows if row["scope_status"] == "eligible_for_stage2"]
    review = [row for row in rows if row["scope_status"] != "eligible_for_stage2"]

    fields = [
        "article_observation_id", "article_id", "source_row_number", "publication",
        "article_date", "outcome_window_start", "outcome_window_end",
        "forecast_cutoff", "raw_color_term", "color_id", "canonical_color_name",
        "nbs_mapping_status", "pantone_equivalent", "pantone_mapping_status",
        "source_article_url", "pantone_reference_url", "season", "year",
        "source_file", "normalization_status",
    ]
    output_rows = []
    seen = set()
    for row in eligible:
        article_url = row["source_article_url"].strip()
        color_id = row["nbs_id"].strip()
        raw_term = row["editorial_color"].strip()
        article_id = stable_id(article_url)
        observation_id = stable_id(article_url, raw_term, color_id)
        if observation_id in seen:
            raise ValueError(f"Duplicate normalized article/color observation: {observation_id}")
        seen.add(observation_id)
        output_rows.append({
            "article_observation_id": observation_id,
            "article_id": article_id,
            "source_row_number": row["source_row_number"],
            "publication": row["publication"],
            "article_date": row["publication_date"],
            "outcome_window_start": "2025-01-01",
            "outcome_window_end": "2025-07-31",
            "forecast_cutoff": "2024-11-30",
            "raw_color_term": raw_term,
            "color_id": color_id,
            "canonical_color_name": row["nbs_color_description"],
            "nbs_mapping_status": "validated_against_color_canonical",
            "pantone_equivalent": row["pantone_equivalent"],
            "pantone_mapping_status": row["pantone_mapping_status"],
            "source_article_url": article_url,
            "pantone_reference_url": row["pantone_reference_url"],
            "season": "Spring",
            "year": "2025",
            "source_file": row["source_file"],
            "normalization_status": "normalized_eligible_ss2025",
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    with REVIEW.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(review)

    print(f"NORMALIZED_ROWS {len(output_rows)}")
    print(f"DISTINCT_ARTICLES {len({r['article_id'] for r in output_rows})}")
    print(f"DISTINCT_CANONICAL_COLORS {len({r['color_id'] for r in output_rows})}")
    print(f"DUPLICATE_OBSERVATIONS {len(output_rows) - len(seen)}")
    print(f"REVIEW_ROWS_CARRIED_FORWARD {len(review)}")
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REVIEW}")


if __name__ == "__main__":
    main()
