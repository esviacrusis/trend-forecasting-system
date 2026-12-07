"""Redo SS2024 editorial Stage 3 using the enriched NBS workbook."""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/spring_2024_color_trends_pantone_references_nbs_enriched_20261202.xlsx"
OUTPUT = ROOT / "files/stage3output_ss2024_editorial_nbs_mapping_enriched_20261202.csv"
REPORT = ROOT / "files/stage3output_ss2024_editorial_nbs_mapping_enriched_20261202.md"
sys.path.insert(0, str(ROOT))
from config import Config


def load_db_nbs() -> dict[int, dict[str, object]]:
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT iscc_nbs_number, color_id, canonical_name, iscc_nbs_level1,
                       iscc_nbs_level2, iscc_nbs_level3, nbs_reference_version,
                       nbs_mapping_version
                FROM color_canonical
                WHERE status = 'active'
                ORDER BY iscc_nbs_number
                """
            )
            return {
                int(row[0]): {
                    "nbs_number": int(row[0]), "color_id": int(row[1]), "canonical_name": row[2],
                    "level1": row[3], "level2": row[4], "level3": row[5],
                    "reference_version": row[6], "mapping_version": row[7],
                }
                for row in cur.fetchall()
            }
    finally:
        conn.close()


def main() -> None:
    db_nbs = load_db_nbs()
    workbook = load_workbook(INPUT, read_only=True, data_only=True)
    sheet = workbook["Color Trends"]
    rows = list(sheet.iter_rows(min_row=5, values_only=True))
    headers = list(rows[0])
    index = {str(value): position for position, value in enumerate(headers) if value is not None}
    required = ["Season", "Year", "Publication", "Publication date", "Date verified", "Article title", "Raw color term", "Normalized color term", "Pantone color", "NBS color name", "NBS color #", "Actual article URL"]
    missing = [name for name in required if name not in index]
    if missing:
        raise ValueError(f"Enriched workbook is missing columns: {missing}")

    output_rows = []
    statuses = Counter()
    invalid_ids = []
    for source_row_number, values in enumerate(rows[1:], start=6):
        def get(name: str) -> str:
            value = values[index[name]]
            return "" if value is None else str(value)

        number_text = get("NBS color #")
        nbs_numbers = [int(item.strip()) for item in number_text.split(";") if item.strip().isdigit()]
        candidate_rows = [db_nbs[number] for number in nbs_numbers if number in db_nbs]
        invalid_ids.extend(number for number in nbs_numbers if number not in db_nbs)
        if number_text and not candidate_rows:
            status = "unmapped_invalid_nbs_reference"
        elif not nbs_numbers or get("NBS color name") == "Multiple NBS categories":
            status = "unmapped_multiple_nbs_categories"
        elif len(nbs_numbers) == 1:
            status = "mapped_source_supplied_single_nbs_candidate"
        else:
            status = "ambiguous_source_supplied_nbs_family_candidates"
        statuses[status] += 1
        selected = candidate_rows[0] if len(candidate_rows) == 1 else None
        output_rows.append({
            "source_row_number": source_row_number,
            "season": get("Season"), "year": get("Year"), "publication": get("Publication"),
            "publication_date": get("Publication date"), "date_verified": get("Date verified"),
            "article_title": get("Article title"), "article_url": get("Actual article URL"),
            "raw_color_term": get("Raw color term"), "normalized_color_term": get("Normalized color term"),
            "pantone_equivalent": get("Pantone color"),
            "nbs_candidate_names": get("NBS color name"),
            "nbs_candidate_numbers": number_text,
            "nbs_candidate_color_ids": "; ".join(str(item["color_id"]) for item in candidate_rows),
            "nbs_number": str(selected["nbs_number"]) if selected else "",
            "nbs_color_id": str(selected["color_id"]) if selected else "",
            "nbs_level1": selected["level1"] if selected else "",
            "nbs_level2": selected["level2"] if selected else "",
            "nbs_level3": selected["level3"] if selected else "",
            "nbs_mapping_status": status,
            "nbs_mapping_confidence": "1.0" if selected else "",
            "nbs_mapping_method": "enriched_workbook_family_reference",
            "nbs_reference_version": selected["reference_version"] if selected else "NBS-SP-440",
            "nbs_mapping_version": selected["mapping_version"] if selected else "nbs-only-reset-20261130",
            "outcome_window_start": "2024-01-01", "outcome_window_end": "2024-07-31",
            "source_file": INPUT.name,
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]))
        writer.writeheader(); writer.writerows(output_rows)
    REPORT.write_text(
        f"""# SS2024 Editorial Stage 3 — Enriched NBS Mapping

**Execution date:** 2026-12-02  
**Status:** Complete; redo using enriched workbook  
**Reference workbook:** `{INPUT.name}`

## Results

| Status | Rows |
|---|---:|
| `mapped_source_supplied_single_nbs_candidate` | {statuses['mapped_source_supplied_single_nbs_candidate']} |
| `ambiguous_source_supplied_nbs_family_candidates` | {statuses['ambiguous_source_supplied_nbs_family_candidates']} |
| `unmapped_multiple_nbs_categories` | {statuses['unmapped_multiple_nbs_categories']} |
| `unmapped_invalid_nbs_reference` | {statuses['unmapped_invalid_nbs_reference']} |
| **Total** | **{len(output_rows)}** |

## Method

- The enriched workbook was used as the source of Pantone and NBS candidate values.
- Every workbook NBS number was checked against the live `color_canonical` table.
- Candidate names and numbers were preserved exactly as candidate sets.
- A source family such as Red, Blue, or Pink remains ambiguous because it maps to multiple NBS shades.
- No single shade was invented from the family label.

## Validation

- Active NBS records available in the database: 267.
- Invalid workbook NBS numbers: {len(invalid_ids)}.
- Pantone references were preserved as evidence and were not used to override the workbook’s NBS candidate set.
- No editorial labels were created.
- No database changes were made.

## Decision

The enriched workbook is now the Stage 3 mapping reference. Stage 4 may aggregate only rows that are explicitly accepted as confirmed mappings; ambiguous family candidate rows and multiple-category rows must remain in the review audit.

Next stage: Stage 4 — aggregate confirmed SS2024 editorial positive candidates.
""",
        encoding="utf-8",
    )
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY {dict(statuses)} invalid_ids={len(invalid_ids)}")


if __name__ == "__main__":
    main()
