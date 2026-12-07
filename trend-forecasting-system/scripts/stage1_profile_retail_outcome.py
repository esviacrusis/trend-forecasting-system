"""Stage 1: profile the validated retail outcome package."""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import psycopg2

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from config import Config  # noqa: E402


INPUT = BASE / "files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv"
OUTPUT = BASE / "files/stage1output_retail_outcome_source_profile_20261202.csv"
REVIEW = BASE / "files/stage1output_retail_outcome_coverage_review_20261202.csv"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))

    nbs_ids = sorted({int(row["iscc_nbs_number"]) for row in rows})
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT iscc_nbs_number
                FROM public.color_canonical
                WHERE iscc_nbs_number = ANY(%s)
                """,
                (nbs_ids,),
            )
            canonical_ids = {int(row[0]) for row in cur.fetchall()}
    finally:
        conn.close()

    fields = list(rows[0].keys()) + [
        "season_normalized", "nbs_canonical_match_status", "product_count_status",
        "outcome_scope_status", "stage1_review_reason",
    ]
    profile = []
    review = []
    for row in rows:
        nbs_id = int(row["iscc_nbs_number"])
        reasons = []
        if row["season"] == "SS" and row["year"] == "2025":
            scope_status = "in_scope_ss2025"
            season_normalized = "Spring"
        else:
            scope_status = "out_of_scope"
            season_normalized = row["season"]
            reasons.append("season/year outside SS2025 scope")
        nbs_status = "matched_color_canonical" if nbs_id in canonical_ids else "not_verified"
        if nbs_status != "matched_color_canonical":
            reasons.append("NBS ID not found in color_canonical")
        product_status = "missing_in_publish_aggregate" if not row["retail_product_count"] else "present"
        if product_status != "present":
            reasons.append("retail_product_count missing; use observation count until reconciled")
        status = "review_required" if reasons else "eligible_for_stage2"
        out = dict(row)
        out.update({
            "season_normalized": season_normalized,
            "nbs_canonical_match_status": nbs_status,
            "product_count_status": product_status,
            "outcome_scope_status": scope_status,
            "stage1_review_reason": "; ".join(reasons),
        })
        profile.append(out)
        if status == "review_required":
            review.append(out)

    for path, data in ((OUTPUT, profile), (REVIEW, review)):
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(data)

    print(f"SOURCE_ROWS {len(rows)}")
    print(f"DISTINCT_NBS_IDS {len(nbs_ids)}")
    print(f"CANONICAL_MATCHES {len(canonical_ids)}")
    print(f"OBSERVATION_TOTAL {sum(int(r['retail_color_observation_count']) for r in rows)}")
    print(f"PRODUCT_COUNT_MISSING_ROWS {sum(not r['retail_product_count'] for r in rows)}")
    print(f"REVIEW_ROWS {len(review)}")
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REVIEW}")


if __name__ == "__main__":
    main()
