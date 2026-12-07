import csv
from pathlib import Path


source_path = Path("/Users/eric/Downloads/editorial_ground_truth_ingest.csv")
output_path = Path(
    "files/stage1output_editorial_ground_truth_ss2025_csv_reference_20261130.csv"
)

with source_path.open(newline="", encoding="utf-8-sig") as source_file:
    reader = csv.DictReader(source_file)
    source_fields = reader.fieldnames or []
    if "season_label" not in source_fields:
        raise ValueError("Required source column missing: season_label")

    rows = []
    for source_row_number, row in enumerate(reader, start=2):
        if row.get("season_label") != "SS2025":
            continue
        row["source_file"] = source_path.name
        row["source_row_number"] = str(source_row_number)
        row["staging_stage"] = "stage_1"
        row["staging_status"] = "ss2025_selected"
        rows.append(row)

output_fields = source_fields + [
    "source_file",
    "source_row_number",
    "staging_stage",
    "staging_status",
]

output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(rows)

if len(rows) != 183:
    raise ValueError(f"Expected 183 SS2025 rows; found {len(rows)}")

print(f"source_rows={sum(1 for _ in source_path.open(encoding='utf-8-sig')) - 1}")
print(f"stage1_rows={len(rows)}")
print(f"output={output_path}")
