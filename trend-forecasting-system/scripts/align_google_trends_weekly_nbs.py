import csv

base = "/Users/eric/Downloads/GT_WomensClothing_2023_2025_v4_package/01_load_data/option_B_two_tables/"
core_source = base + "gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE.csv"
ext_source = base + "gt_timeseries_ext_womensclothing_2023_2025_weekly.csv"
nbs_reference_source = "/private/tmp/nbs_color_canonical_267.csv"
core_output = "files/gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE_nbs_aligned.csv"
ext_output = "files/gt_timeseries_ext_womensclothing_2023_2025_weekly_nbs_aligned.csv"

reference = {}
with open(nbs_reference_source, newline="") as reference_file:
    for row in csv.DictReader(reference_file):
        reference[row["iscc_nbs_number"]] = row

with open(core_source, newline="") as core_file:
    core_rows = list(csv.DictReader(core_file))

core_fields = list(core_rows[0].keys())
for field in ["source_color_id", "canonical_color_id", "nbs_mapping_version", "nbs_reference_version"]:
    if field not in core_fields:
        core_fields.append(field)

core_lookup = {}
for row in core_rows:
    source_color_id = row["color_id"]
    nbs_number = row["iscc_nbs_number"]
    if nbs_number not in reference:
        raise ValueError(f"NBS number {nbs_number} is not in the authoritative reference")
    row["source_color_id"] = source_color_id
    row["color_id"] = nbs_number
    row["canonical_color_id"] = nbs_number
    row["nbs_mapping_version"] = "nbs-only-reset-20261130"
    row["nbs_reference_version"] = "NBS-SP-440"
    key = (row["date"], source_color_id, row["rank_group"], row["source_run_label"])
    core_lookup[key] = row

with open(core_output, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=core_fields)
    writer.writeheader()
    writer.writerows(core_rows)

with open(ext_source, newline="") as ext_file:
    ext_rows = list(csv.DictReader(ext_file))

ext_fields = list(ext_rows[0].keys())
for field in [
    "source_color_id", "color", "canonical_name", "iscc_nbs_number",
    "iscc_nbs_level1", "iscc_nbs_level2", "iscc_nbs_level3", "category",
    "geography", "source_file", "mapping_status", "nbs_mapping_version",
    "nbs_reference_version",
]:
    if field not in ext_fields:
        ext_fields.append(field)

for row in ext_rows:
    source_color_id = row["color_id"]
    key = (row["date"], source_color_id, row["rank_group"], row["source_run_label"])
    mapped = core_lookup.get(key)
    if mapped is None:
        raise ValueError(f"No CORE mapping for EXT key {key}")
    row["source_color_id"] = source_color_id
    row["color_id"] = mapped["iscc_nbs_number"]
    row["color"] = mapped["color"]
    row["canonical_name"] = mapped["canonical_name"]
    row["iscc_nbs_number"] = mapped["iscc_nbs_number"]
    row["iscc_nbs_level1"] = mapped["iscc_nbs_level1"]
    row["iscc_nbs_level2"] = mapped["iscc_nbs_level2"]
    row["iscc_nbs_level3"] = mapped["iscc_nbs_level3"]
    row["category"] = mapped["category"]
    row["geography"] = mapped["geography"]
    row["source_file"] = mapped["source_file"]
    row["mapping_status"] = mapped["mapping_status"]
    row["nbs_mapping_version"] = "nbs-only-reset-20261130"
    row["nbs_reference_version"] = "NBS-SP-440"

with open(ext_output, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=ext_fields)
    writer.writeheader()
    writer.writerows(ext_rows)

print(f"core_rows={len(core_rows)} core_output={core_output}")
print(f"ext_rows={len(ext_rows)} ext_output={ext_output}")
