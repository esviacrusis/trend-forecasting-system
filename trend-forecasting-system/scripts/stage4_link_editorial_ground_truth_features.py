"""Stage 4: link editorial positive candidates to engineered features."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import psycopg2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import Config


BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "files/stage3output_editorial_ground_truth_confirmed_positive_candidates_20261201.csv"
LINKED_OUTPUT = BASE / "files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv"
UNMATCHED_OUTPUT = BASE / "files/stage4output_editorial_ground_truth_unlinked_candidates_20261201.csv"
RUN_ID = "bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        candidates = list(csv.DictReader(handle))

    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT feature_id, color_id, season, year,
                       feature_window_start, feature_window_end, run_id
                FROM public.engineered_features
                WHERE run_id = %s::uuid
                  AND season = 'Spring'
                  AND year = 2025
                ORDER BY color_id
                """,
                (RUN_ID,),
            )
            feature_rows = cur.fetchall()
    finally:
        conn.close()

    feature_by_color = {}
    duplicate_colors = set()
    for row in feature_rows:
        color_id = str(row[1])
        if color_id in feature_by_color:
            duplicate_colors.add(color_id)
        feature_by_color[color_id] = row
    if duplicate_colors:
        raise ValueError(f"Duplicate feature rows for colors: {sorted(duplicate_colors)}")

    linked_fields = [
        "feature_id", "color_id", "canonical_color_name", "season", "year",
        "feature_window_start", "feature_window_end", "feature_run_id",
        "editorial_label_candidate", "observation_count", "unique_article_count",
        "publication_count", "publications", "raw_color_terms", "article_dates",
        "source_article_urls", "outcome_window_start", "outcome_window_end",
        "forecast_cutoff", "source_file", "linkage_status",
    ]
    unmatched_fields = [
        "color_id", "canonical_color_name", "season", "year", "observation_count",
        "unique_article_count", "publication_count", "publications", "raw_color_terms",
        "article_dates", "source_article_urls", "outcome_window_start",
        "outcome_window_end", "forecast_cutoff", "source_file", "linkage_status",
        "linkage_reason",
    ]
    linked = []
    unmatched = []
    for candidate in candidates:
        feature = feature_by_color.get(candidate["color_id"])
        if feature is None:
            unmatched.append({**{field: candidate.get(field, "") for field in unmatched_fields if field in candidate},
                              "linkage_status": "unlinked",
                              "linkage_reason": "no Spring 2025 feature row in selected run"})
            continue
        feature_id, color_id, season, year, window_start, window_end, feature_run_id = feature
        linked.append({
            "feature_id": str(feature_id),
            "color_id": str(color_id),
            "canonical_color_name": candidate["canonical_color_name"],
            "season": season,
            "year": str(year),
            "feature_window_start": str(window_start),
            "feature_window_end": str(window_end),
            "feature_run_id": str(feature_run_id),
            "editorial_label_candidate": candidate["editorial_label_candidate"],
            "observation_count": candidate["observation_count"],
            "unique_article_count": candidate["unique_article_count"],
            "publication_count": candidate["publication_count"],
            "publications": candidate["publications"],
            "raw_color_terms": candidate["raw_color_terms"],
            "article_dates": candidate["article_dates"],
            "source_article_urls": candidate["source_article_urls"],
            "outcome_window_start": candidate["outcome_window_start"],
            "outcome_window_end": candidate["outcome_window_end"],
            "forecast_cutoff": candidate["forecast_cutoff"],
            "source_file": candidate["source_file"],
            "linkage_status": "linked_to_feature_run",
        })

    with LINKED_OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=linked_fields)
        writer.writeheader()
        writer.writerows(linked)
    with UNMATCHED_OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=unmatched_fields)
        writer.writeheader()
        writer.writerows(unmatched)

    print(f"CANDIDATES {len(candidates)}")
    print(f"FEATURE_ROWS_IN_RUN {len(feature_rows)}")
    print(f"LINKED_ROWS {len(linked)}")
    print(f"UNMATCHED_ROWS {len(unmatched)}")
    print(f"DISTINCT_FEATURE_IDS {len({r['feature_id'] for r in linked})}")
    print(f"WROTE {LINKED_OUTPUT}")
    print(f"WROTE {UNMATCHED_OUTPUT}")


if __name__ == "__main__":
    main()
