"""Enrich the Spring 2024 workbook with NBS names and numbers."""

from __future__ import annotations

import sys
from pathlib import Path

import psycopg2
from openpyxl import load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font

ROOT = Path(__file__).resolve().parents[1]
INPUT = Path("/Users/eric/Downloads/spring_2024_color_trends_pantone_references (2).xlsx")
OUTPUT = ROOT / "files/spring_2024_color_trends_pantone_references_nbs_enriched_20261202.xlsx"
sys.path.insert(0, str(ROOT))
from config import Config


def load_nbs_by_family() -> dict[str, list[tuple[int, str]]]:
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT iscc_nbs_level1, iscc_nbs_number, canonical_name
                FROM color_canonical
                WHERE status = 'active'
                ORDER BY iscc_nbs_level1, iscc_nbs_number
                """
            )
            result: dict[str, list[tuple[int, str]]] = {}
            for family, number, name in cur.fetchall():
                result.setdefault(family.strip().lower(), []).append((int(number), name))
            return result
    finally:
        conn.close()


def main() -> None:
    nbs_by_family = load_nbs_by_family()
    workbook = load_workbook(INPUT)
    sheet = workbook["Color Trends"]
    header_row = 5
    headers = {sheet.cell(header_row, column).value: column for column in range(1, sheet.max_column + 1)}
    old_nbs_col = headers.get("NBS color equivalent")
    if old_nbs_col is None:
        raise ValueError("The workbook does not contain the expected NBS color equivalent column.")

    # Insert one column immediately after the old NBS field, preserving all later fields.
    sheet.insert_cols(old_nbs_col + 1, 1)
    sheet.cell(header_row, old_nbs_col).value = "NBS color name"
    sheet.cell(header_row, old_nbs_col + 1).value = "NBS color #"
    sheet.cell(header_row, old_nbs_col).comment = Comment(
        "Values are resolved from color_canonical using the source NBS family. "
        "Multiple names/numbers indicate that the source supplied a family, not a unique NBS shade.",
        "Codex",
    )
    sheet.cell(header_row, old_nbs_col + 1).comment = Comment(
        "ISCC-NBS numeric identifiers from color_canonical. Semicolon-separated values are valid candidates, not a final single-shade selection.",
        "Codex",
    )

    for row in range(header_row + 1, sheet.max_row + 1):
        source_value = sheet.cell(row, old_nbs_col).value
        source_text = str(source_value or "").strip()
        if " - " in source_text:
            family = source_text.split(" - ", 1)[1].strip()
            candidates = nbs_by_family.get(family.lower(), [])
        else:
            family = ""
            candidates = []
        if candidates:
            names = "; ".join(name for _, name in candidates)
            numbers = "; ".join(str(number) for number, _ in candidates)
        elif source_text == "Multiple NBS categories":
            names = "Multiple NBS categories"
            numbers = ""
        else:
            names = source_text
            numbers = ""
        sheet.cell(row, old_nbs_col).value = names
        sheet.cell(row, old_nbs_col + 1).value = numbers
        sheet.cell(row, old_nbs_col).alignment = Alignment(vertical="top", wrap_text=True)
        sheet.cell(row, old_nbs_col + 1).alignment = Alignment(vertical="top", wrap_text=True)

    sheet.cell(header_row, old_nbs_col).font = Font(bold=True)
    sheet.cell(header_row, old_nbs_col + 1).font = Font(bold=True)
    sheet.column_dimensions["K"].width = 42
    sheet.column_dimensions["L"].width = 28
    workbook.save(OUTPUT)
    print(f"WROTE {OUTPUT}")
    print(f"ROWS {sheet.max_row - header_row}")
    print(f"NBS_FAMILIES {len(nbs_by_family)}")


if __name__ == "__main__":
    main()
