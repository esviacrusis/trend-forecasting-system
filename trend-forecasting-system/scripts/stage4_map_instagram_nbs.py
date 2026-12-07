import csv

source_path = "files/stage3output_instagram_extractions_post_resolution_20261130.csv"
nbs_reference_path = "/private/tmp/nbs_color_canonical_267.csv"
output_path = "files/stage4output_instagram_extractions_nbs_mapped_20261130.csv"

aliases = {
    "dark grayish yellow brown": "Dark grayish yellowish brown",
}

reference = {}
with open(nbs_reference_path, newline="") as reference_file:
    for row in csv.DictReader(reference_file):
        reference[row["canonical_name"].strip().lower()] = row

with open(source_path, newline="") as source_file:
    reader = csv.DictReader(source_file)
    rows = list(reader)
    fieldnames = list(reader.fieldnames or [])

new_fields = [
    "canonical_color_id", "iscc_nbs_number", "iscc_nbs_level1",
    "iscc_nbs_level2", "iscc_nbs_level3", "nbs_mapping_status",
    "nbs_mapping_confidence", "evidence_type", "nbs_mapping_version",
    "nbs_reference_version", "nbs_mapping_note",
]
for field in new_fields:
    if field not in fieldnames:
        fieldnames.append(field)

unresolved = []
alias_count = 0
for row in rows:
    source_name = (row.get("iscc_nbs_shade_name") or "").strip()
    official_name = aliases.get(source_name.lower(), source_name)
    if official_name.lower() != source_name.lower():
        alias_count += 1
    match = reference.get(official_name.lower())
    if match is None:
        unresolved.append(source_name)
        for field in new_fields:
            row[field] = ""
        row["nbs_mapping_status"] = "unresolved"
    else:
        row.update({
            "canonical_color_id": match["iscc_nbs_number"],
            "iscc_nbs_number": match["iscc_nbs_number"],
            "iscc_nbs_level1": match["iscc_nbs_level1"],
            "iscc_nbs_level2": match["iscc_nbs_level2"],
            "iscc_nbs_level3": match["iscc_nbs_level3"],
            "nbs_mapping_status": "mapped",
            "nbs_mapping_confidence": "1.0" if official_name.lower() == source_name.lower() else "0.99",
            "evidence_type": "image",
            "nbs_mapping_version": "nbs-only-reset-20261130",
            "nbs_reference_version": "NBS-SP-440",
            "nbs_mapping_note": (
                f"alias normalized to official NBS name: {official_name}"
                if official_name.lower() != source_name.lower()
                else "exact official NBS Level 3 name match"
            ),
        })

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"source_rows={len(rows)} mapped_rows={len(rows)-len(unresolved)} aliases_applied={alias_count} unresolved_rows={len(unresolved)} unique_nbs={len({r['iscc_nbs_number'] for r in rows if r['iscc_nbs_number']})} output={output_path}")
if unresolved:
    print("unresolved_names=" + ", ".join(sorted(set(unresolved))))
