"""Stage 3: aggregate normalized editorial evidence into positive candidates."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage2output_editorial_ground_truth_article_observations_20261201.csv"
OUTPUT = BASE / "files/stage3output_editorial_ground_truth_confirmed_positive_candidates_20261201.csv"
REVIEW = BASE / "files/stage3output_editorial_ground_truth_insufficient_unmatched_20261201.csv"


def unique_join(values: list[str]) -> str:
    return "; ".join(sorted({str(value).strip() for value in values if str(value).strip()}))


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))

    groups = defaultdict(list)
    for row in rows:
        groups[(row["color_id"], row["season"], row["year"])].append(row)

    fields = [
        "color_id", "canonical_color_name", "season", "year", "observation_count",
        "unique_article_count", "publication_count", "publications", "raw_color_terms",
        "article_dates", "source_article_urls", "evidence_status", "editorial_label_candidate",
        "outcome_window_start", "outcome_window_end", "forecast_cutoff", "source_file",
    ]
    candidates = []
    for (color_id, season, year), group in sorted(groups.items(), key=lambda item: int(item[0][0])):
        candidates.append({
            "color_id": color_id,
            "canonical_color_name": group[0]["canonical_color_name"],
            "season": season,
            "year": year,
            "observation_count": str(len(group)),
            "unique_article_count": str(len({row["article_id"] for row in group})),
            "publication_count": str(len({row["publication"] for row in group})),
            "publications": unique_join([row["publication"] for row in group]),
            "raw_color_terms": unique_join([row["raw_color_term"] for row in group]),
            "article_dates": unique_join([row["article_date"] for row in group]),
            "source_article_urls": unique_join([row["source_article_url"] for row in group]),
            "evidence_status": "confirmed_positive_candidate",
            "editorial_label_candidate": "1",
            "outcome_window_start": group[0]["outcome_window_start"],
            "outcome_window_end": group[0]["outcome_window_end"],
            "forecast_cutoff": group[0]["forecast_cutoff"],
            "source_file": group[0]["source_file"],
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(candidates)

    # Stage 2 already isolated the review population. Keep a clearly named
    # Stage 3 copy so the aggregation stage has a complete audit trail.
    stage2_review = BASE / "files/stage2output_editorial_ground_truth_scope_review_20261201.csv"
    with stage2_review.open(newline="", encoding="utf-8-sig") as source:
        review_rows = list(csv.DictReader(source))
    if review_rows:
        with REVIEW.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=review_rows[0].keys())
            writer.writeheader()
            writer.writerows(review_rows)
    else:
        REVIEW.write_text("", encoding="utf-8")

    print(f"SOURCE_OBSERVATIONS {len(rows)}")
    print(f"CONFIRMED_POSITIVE_CANDIDATES {len(candidates)}")
    print(f"REVIEW_ROWS {len(review_rows)}")
    print(f"CANDIDATE_OBSERVATION_TOTAL {sum(int(r['observation_count']) for r in candidates)}")
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REVIEW}")


if __name__ == "__main__":
    main()
