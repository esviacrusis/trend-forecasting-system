import csv

stage3_path = "files/stage3output_runway_color_presence_show_look_resolution_20261123.csv"
nbs_reference_path = "/private/tmp/nbs_color_canonical_267.csv"
output_path = "files/stage4output_runway_color_presence_nbs_only_20261130.csv"

aliases = {
    "dark grayish yellow brown": "Dark grayish yellowish brown",
}

reference = {}
with open(nbs_reference_path, newline="") as reference_file:
    for row in csv.DictReader(reference_file):
        reference[row["canonical_name"].strip().lower()] = row

with open(stage3_path, newline="") as stage3_file:
    rows = list(csv.DictReader(stage3_file))

extra_fields = [
    "nbs_l1_color_id", "nbs_l2_color_id", "nbs_l3_color_id",
    "nbs_mapping_status", "nbs_mapping_confidence", "nbs_mapping_version",
    "nbs_reference_version", "nbs_mapping_note",
]
fieldnames = list(rows[0].keys()) + extra_fields
unresolved = []
alias_count = 0

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        source_name = (row.get("iscc_nbs_shade_name") or "").strip()
        official_name = aliases.get(source_name.lower(), source_name)
        if official_name.lower() != source_name.lower():
            alias_count += 1
        match = reference.get(official_name.lower())
        if match is None:
            unresolved.append(source_name)
            row.update({field: "" for field in extra_fields})
        else:
            row.update({
                "nbs_l1_color_id": "",
                "nbs_l2_color_id": "",
                "nbs_l3_color_id": match["iscc_nbs_number"],
                "nbs_mapping_status": "mapped",
                "nbs_mapping_confidence": "1.0" if official_name.lower() == source_name.lower() else "0.99",
                "nbs_mapping_version": "nbs-only-reset-20261130",
                "nbs_reference_version": "NBS-SP-440",
                "nbs_mapping_note": (
                    f"alias normalized to official NBS name: {official_name}"
                    if official_name.lower() != source_name.lower()
                    else "exact official NBS Level 3 name match"
                ),
            })
        writer.writerow(row)

print(f"stage3_rows={len(rows)} stage4_rows={len(rows)} aliases_applied={alias_count} unresolved={len(unresolved)} output={output_path}")
if unresolved:
    print("unresolved_names=" + ", ".join(sorted(set(unresolved))))
