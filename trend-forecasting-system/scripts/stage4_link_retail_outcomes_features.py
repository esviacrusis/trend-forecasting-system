"""Stage 4: link provisional retail outcomes to engineered features."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import psycopg2

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from config import Config  # noqa: E402


INPUT = BASE / "files/stage3output_retail_adoption_labeled_20261202.csv"
LINKED_OUTPUT = BASE / "files/stage4output_retail_feature_linkage_20261202.csv"
UNLINKED_OUTPUT = BASE / "files/stage4output_retail_unlinked_outcomes_20261202.csv"
RUN_ID = "bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        outcomes = list(csv.DictReader(handle))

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
        "retail_adoption_label", "retail_label_status", "retail_adoption_score",
        "retail_observation_count", "retail_product_count", "retail_retailer_count",
        "retail_source_color_term_count", "outcome_window_start", "outcome_window_end",
        "period_basis", "retail_adoption_status", "nbs_mapping_status",
        "nbs_mapping_confidence", "source_stage", "source_file", "linkage_status",
    ]
    unmatched_fields = [
        "color_id", "canonical_color_name", "season", "year", "retail_adoption_label",
        "retail_label_status", "retail_observation_count", "retail_product_count",
        "retail_retailer_count", "outcome_window_start", "outcome_window_end",
        "source_file", "linkage_status", "linkage_reason",
    ]
    linked = []
    unmatched = []
    for outcome in outcomes:
        feature = feature_by_color.get(outcome["color_id"])
        if feature is None:
            unmatched.append({
                key: outcome.get(key, "") for key in unmatched_fields
                if key not in {"linkage_status", "linkage_reason"}
            } | {
                "linkage_status": "unlinked",
                "linkage_reason": "no Spring 2025 feature row in selected run",
            })
            continue
        feature_id, color_id, season, year, window_start, window_end, feature_run_id = feature
        linked.append({
            "feature_id": str(feature_id),
            "color_id": str(color_id),
            "canonical_color_name": outcome["canonical_color_name"],
            "season": season,
            "year": str(year),
            "feature_window_start": str(window_start),
            "feature_window_end": str(window_end),
            "feature_run_id": str(feature_run_id),
            "retail_adoption_label": outcome["retail_adoption_label"],
            "retail_label_status": outcome["retail_label_status"],
            "retail_adoption_score": outcome["retail_adoption_score"],
            "retail_observation_count": outcome["retail_observation_count"],
            "retail_product_count": outcome["retail_product_count"],
            "retail_retailer_count": outcome["retail_retailer_count"],
            "retail_source_color_term_count": outcome["retail_source_color_term_count"],
            "outcome_window_start": outcome["outcome_window_start"],
            "outcome_window_end": outcome["outcome_window_end"],
            "period_basis": outcome["period_basis"],
            "retail_adoption_status": outcome["retail_adoption_status"],
            "nbs_mapping_status": outcome["nbs_mapping_status"],
            "nbs_mapping_confidence": outcome["nbs_mapping_confidence"],
            "source_stage": outcome["source_stage"],
            "source_file": outcome["source_file"],
            "linkage_status": "linked_to_feature_run",
        })

    with LINKED_OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=linked_fields)
        writer.writeheader()
        writer.writerows(linked)
    with UNLINKED_OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=unmatched_fields)
        writer.writeheader()
        writer.writerows(unmatched)

    print(f"OUTCOME_ROWS {len(outcomes)}")
    print(f"FEATURE_ROWS_IN_RUN {len(feature_rows)}")
    print(f"LINKED_ROWS {len(linked)}")
    print(f"UNLINKED_ROWS {len(unmatched)}")
    print(f"DISTINCT_FEATURE_IDS {len({r['feature_id'] for r in linked})}")
    print(f"WROTE {LINKED_OUTPUT}")
    print(f"WROTE {UNLINKED_OUTPUT}")


if __name__ == "__main__":
    main()
