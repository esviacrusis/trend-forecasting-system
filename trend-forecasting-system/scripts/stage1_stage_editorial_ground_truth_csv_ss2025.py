import csv

source_path = "/Users/eric/Downloads/editorial_ground_truth_ingest.csv"
nbs_reference_path = "/private/tmp/nbs_color_canonical_267.csv"
output_path = "files/stage1output_editorial_ground_truth_ss2025_csv_reference_nbs_aligned_20261130.csv"

reference = {}
with open(nbs_reference_path, newline="") as reference_file:
    for row in csv.DictReader(reference_file):
        reference[row["canonical_name"].strip().lower()] = row

with open(source_path, newline="") as source_file:
    rows = [row for row in csv.DictReader(source_file) if row.get("season_label") == "SS2025"]

new_fields = [
    "source_color_id", "iscc_nbs_number", "canonical_color_id",
    "nbs_mapping_status", "nbs_mapping_version", "nbs_reference_version",
    "staging_status",
]
fieldnames = list(rows[0].keys()) + new_fields

for row in rows:
    source_color_id = row["color_id"]
    match = reference.get(row["iscc_level3"].strip().lower())
    if match is None:
        raise ValueError(f"No NBS reference match for {row['iscc_level3']}")
    row["source_color_id"] = source_color_id
    row["iscc_nbs_number"] = match["iscc_nbs_number"]
    row["canonical_color_id"] = match["iscc_nbs_number"]
    row["nbs_mapping_status"] = "mapped"
    row["nbs_mapping_version"] = "nbs-only-reset-20261130"
    row["nbs_reference_version"] = "NBS-SP-440"
    row["staging_status"] = "ss2025_reference_nbs_aligned"

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"ss2025_rows={len(rows)} positive_labels={sum(row['editorial_label']=='1' for row in rows)} negative_labels={sum(row['editorial_label']=='0' for row in rows)} output={output_path}")
