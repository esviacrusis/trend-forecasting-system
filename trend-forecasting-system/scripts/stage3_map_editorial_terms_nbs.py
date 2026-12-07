import csv
import re
import unicodedata
from pathlib import Path


source_path = Path(
    "files/stage2output_editorial_ground_truth_ss2025_terms_normalized_20261130.csv"
)
nbs_reference_path = Path("/private/tmp/nbs_color_canonical_267.csv")
output_path = Path(
    "files/stage3output_editorial_ground_truth_ss2025_terms_nbs_candidates_20261130.csv"
)


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = "".join(character for character in value if not unicodedata.combining(character))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[-_/]+", " ", value)
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


with nbs_reference_path.open(newline="", encoding="utf-8") as reference_file:
    reference_rows = list(csv.DictReader(reference_file))

canonical_by_term = {}
for reference_row in reference_rows:
    for name in {reference_row["canonical_name"], reference_row["iscc_nbs_level3"]}:
        canonical_by_term[normalize_term(name)] = reference_row

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

output_rows = []
for source_row in source_rows:
    normalized_term = source_row["normalized_color_term"]
    match = canonical_by_term.get(normalized_term)
    output_row = dict(source_row)

    output_row["canonical_color_id"] = ""
    output_row["iscc_nbs_number"] = ""
    output_row["iscc_nbs_level1"] = ""
    output_row["iscc_nbs_level2"] = ""
    output_row["iscc_nbs_level3"] = ""
    output_row["nbs_mapping_status"] = "not_reviewed"
    output_row["nbs_mapping_confidence"] = ""
    output_row["nbs_mapping_method"] = "pending_alias_or_human_review"
    output_row["nbs_mapping_version"] = "editorial-text-exact-only-20261130"
    output_row["nbs_reference_version"] = "NBS-SP-440"
    output_row["candidate_nbs_numbers"] = ""
    output_row["candidate_nbs_names"] = ""
    output_row["mapping_notes"] = (
        "No exact canonical NBS name match; alias or human review required."
    )

    if match is not None:
        output_row["canonical_color_id"] = match["color_id"]
        output_row["iscc_nbs_number"] = match["iscc_nbs_number"]
        output_row["iscc_nbs_level1"] = match["iscc_nbs_level1"]
        output_row["iscc_nbs_level2"] = match["iscc_nbs_level2"]
        output_row["iscc_nbs_level3"] = match["iscc_nbs_level3"]
        output_row["nbs_mapping_status"] = "mapped_exact"
        output_row["nbs_mapping_confidence"] = "1.0"
        output_row["nbs_mapping_method"] = "exact_canonical_name"
        output_row["candidate_nbs_numbers"] = match["iscc_nbs_number"]
        output_row["candidate_nbs_names"] = match["canonical_name"]
        output_row["mapping_notes"] = "Exact normalized match to canonical NBS name."

    output_row["staging_stage"] = "stage_3"
    output_row["staging_status"] = "ss2025_nbs_candidate_mapping"
    output_rows.append(output_row)

output_fields = list(source_rows[0].keys()) + [
    "canonical_color_id",
    "iscc_nbs_number",
    "iscc_nbs_level1",
    "iscc_nbs_level2",
    "iscc_nbs_level3",
    "nbs_mapping_status",
    "nbs_mapping_confidence",
    "nbs_mapping_method",
    "nbs_mapping_version",
    "nbs_reference_version",
    "candidate_nbs_numbers",
    "candidate_nbs_names",
    "mapping_notes",
]

output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

mapped = sum(row["nbs_mapping_status"] == "mapped_exact" for row in output_rows)
not_reviewed = sum(row["nbs_mapping_status"] == "not_reviewed" for row in output_rows)
print(f"source_rows={len(source_rows)}")
print(f"mapped_exact_rows={mapped}")
print(f"not_reviewed_rows={not_reviewed}")
print(f"output={output_path}")
