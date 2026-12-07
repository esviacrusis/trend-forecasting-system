"""Stage 1: profile and validate the selected editorial workbook."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook


SOURCE = Path("/Users/eric/Downloads/Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx")
BASE = Path(__file__).resolve().parents[1]
PROFILE_OUTPUT = BASE / "files/stage1output_editorial_ground_truth_nbs_validation_20261201.csv"
REVIEW_OUTPUT = BASE / "files/stage1output_editorial_ground_truth_scope_review_20261201.csv"

NBS_IDS = {
    7, 11, 13, 14, 28, 34, 36, 55, 56, 60, 68, 69, 71, 73, 82, 83,
    86, 89, 119, 122, 139, 141, 143, 177, 180, 181, 198, 263, 265,
}


def normalize_date(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if value is None:
        return ""
    return str(value).strip()


def main() -> None:
    workbook = load_workbook(SOURCE, read_only=True, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    headers = [str(h).strip() if h is not None else "" for h in rows[0]]
    source_rows = [dict(zip(headers, row)) for row in rows[1:] if any(value is not None for value in row)]

    fields = [
        "source_row_number", "season_source", "season_normalized", "publication_date",
        "publication_date_status", "publication", "source_article_url", "editorial_color",
        "pantone_equivalent", "pantone_mapping_status", "pantone_reference_url", "nbs_id",
        "nbs_color_description", "nbs_canonical_match_status", "scope_status", "review_reason",
        "source_file",
    ]
    profile_rows = []
    review_rows = []
    for row_number, row in enumerate(source_rows, start=2):
        season_source = str(row["Season"]).strip()
        if season_source in {"Spring 2025", "Spring/Summer 2025"}:
            season_normalized = "Spring"
            season_scope = "in_scope_ss2025"
        else:
            season_normalized = season_source
            season_scope = "out_of_scope_season"

        publication_date = normalize_date(row["Publication date"])
        date_status = "verified" if publication_date and publication_date != "Unverified" else "unverified"
        reasons = []
        if season_scope != "in_scope_ss2025":
            reasons.append("season is outside SS2025 scope")
        if date_status != "verified":
            reasons.append("publication date is unverified")
        if reasons:
            scope_status = "review_required"
            review_reason = "; ".join(reasons)
        else:
            scope_status = "eligible_for_stage2"
            review_reason = ""

        nbs_id = int(row["NBS ID"]) if row["NBS ID"] is not None else None
        nbs_status = "matched_color_canonical" if nbs_id in NBS_IDS else "not_verified"
        out = {
            "source_row_number": row_number,
            "season_source": season_source,
            "season_normalized": season_normalized,
            "publication_date": publication_date,
            "publication_date_status": date_status,
            "publication": row["Publication"],
            "source_article_url": row["Source article URL"],
            "editorial_color": row["Editorial color"],
            "pantone_equivalent": row["Pantone equivalent"],
            "pantone_mapping_status": row["Editorial Color to Pantone - Status"],
            "pantone_reference_url": row["Pantone/reference URL"],
            "nbs_id": nbs_id,
            "nbs_color_description": row["NBS color description"],
            "nbs_canonical_match_status": nbs_status,
            "scope_status": scope_status,
            "review_reason": review_reason,
            "source_file": SOURCE.name,
        }
        profile_rows.append(out)
        if scope_status == "review_required" or nbs_status != "matched_color_canonical":
            review_rows.append(out)

    for path, data in ((PROFILE_OUTPUT, profile_rows), (REVIEW_OUTPUT, review_rows)):
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(data)

    print(f"PROFILE_ROWS {len(profile_rows)}")
    print(f"ELIGIBLE_ROWS {sum(r['scope_status'] == 'eligible_for_stage2' for r in profile_rows)}")
    print(f"REVIEW_ROWS {len(review_rows)}")
    print(f"DISTINCT_TERMS {len({r['editorial_color'] for r in profile_rows})}")
    print(f"DISTINCT_NBS_IDS {len({r['nbs_id'] for r in profile_rows})}")
    print(f"WROTE {PROFILE_OUTPUT}")
    print(f"WROTE {REVIEW_OUTPUT}")


if __name__ == "__main__":
    main()
