import csv
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET


stage2_path = Path(
    "files/stage2output_editorial_ground_truth_ss2025_terms_normalized_20261130.csv"
)
validation_workbook = Path(
    "/Users/eric/Downloads/Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx"
)
nbs_reference_path = Path("/private/tmp/nbs_color_canonical_267.csv")
output_path = Path(
    "files/stage3output_editorial_ground_truth_ss2025_terms_nbs_validated_20261130.csv"
)

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = "".join(character for character in value if not unicodedata.combining(character))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[-_/]+", " ", value)
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def read_validation_rows(path: Path):
    with ZipFile(path) as workbook:
        shared = []
        shared_root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
        for item in shared_root.findall("main:si", NS):
            shared.append(
                "".join(text.text or "" for text in item.iter("{%s}t" % NS["main"]))
            )
        sheet_root = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
        matrix = []
        for row in sheet_root.findall(".//main:sheetData/main:row", NS):
            values = []
            for cell in row.findall("main:c", NS):
                value = cell.find("main:v", NS)
                text = "" if value is None else value.text or ""
                if cell.attrib.get("t") == "s" and text:
                    text = shared[int(text)]
                elif cell.attrib.get("t") == "inlineStr":
                    text = "".join(text_node.text or "" for text_node in cell.iter("{%s}t" % NS["main"]))
                values.append(text)
            matrix.append(values)

    header_index = next(
        index
        for index, row in enumerate(matrix)
        if row and "Editorial color" in row and ("NBS ID" in row or "NBS color ID" in row)
    )
    headers = matrix[header_index]
    rows = []
    for values in matrix[header_index + 1 :]:
        if not values or not values[0].strip():
            continue
        rows.append({headers[index]: values[index] if index < len(values) else "" for index in range(len(headers))})
    return rows


with stage2_path.open(newline="", encoding="utf-8") as stage2_file:
    stage2_rows = list(csv.DictReader(stage2_file))
with nbs_reference_path.open(newline="", encoding="utf-8") as nbs_file:
    nbs_rows = {int(row["iscc_nbs_number"]): row for row in csv.DictReader(nbs_file)}

validation_rows = {
    normalize_term(row["Editorial color"]): row
    for row in read_validation_rows(validation_workbook)
}

output_rows = []
for source_row in stage2_rows:
    term = source_row["normalized_color_term"]
    output_row = dict(source_row)
    validation = validation_rows.get(term)
    exact_nbs = {"white": 263, "deep brown": 56}.get(term)

    fields = {
        "canonical_color_id": "",
        "iscc_nbs_number": "",
        "iscc_nbs_level1": "",
        "iscc_nbs_level2": "",
        "iscc_nbs_level3": "",
        "nbs_mapping_status": "not_reviewed",
        "nbs_mapping_confidence": "",
        "nbs_mapping_method": "pending_alias_or_human_review",
        "nbs_mapping_version": "editorial-validation-workbook-20261130",
        "nbs_reference_version": "NBS-SP-440",
        "mapping_source": "",
        "pantone_candidate": "",
        "validating_color": "",
        "source_validation_url": "",
        "pantone_url": "",
        "validation_status": "",
        "evaluator_review_status": "not_selected",
        "mapping_notes": "No approved NBS mapping yet; alias or evaluator review required.",
    }

    if exact_nbs is not None:
        nbs = nbs_rows[exact_nbs]
        fields.update(
            {
                "canonical_color_id": nbs["color_id"],
                "iscc_nbs_number": nbs["iscc_nbs_number"],
                "iscc_nbs_level1": nbs["iscc_nbs_level1"],
                "iscc_nbs_level2": nbs["iscc_nbs_level2"],
                "iscc_nbs_level3": nbs["iscc_nbs_level3"],
                "nbs_mapping_status": "mapped_exact",
                "nbs_mapping_confidence": "1.0",
                "nbs_mapping_method": "exact_canonical_name",
                "mapping_source": "NBS-SP-440 canonical reference",
                "evaluator_review_status": "not_required_for_exact_match",
                "mapping_notes": "Exact normalized match to canonical NBS name.",
            }
        )
    elif validation is not None:
        nbs_number = int(float(validation.get("NBS ID") or validation["NBS color ID"]))
        nbs = nbs_rows[nbs_number]
        validation_status = validation.get("Status") or validation["Editorial Color to Pantone - Status"]
        approximate_statuses = {
            "Inferred",
            "Inferred; metallic effect not represented",
            "Alternative supported",
            "Pantone-name validation",
            "Exact-name candidate",
            "Broad editorial category",
            "Metallic system required",
        }
        mapping_status = "ambiguous" if validation_status in approximate_statuses else "mapped_alias"
        confidence = "0.70" if mapping_status == "ambiguous" else "0.85"
        fields.update(
            {
                "canonical_color_id": nbs["color_id"],
                "iscc_nbs_number": str(nbs_number),
                "iscc_nbs_level1": nbs["iscc_nbs_level1"],
                "iscc_nbs_level2": nbs["iscc_nbs_level2"],
                "iscc_nbs_level3": nbs["iscc_nbs_level3"],
                "nbs_mapping_status": mapping_status,
                "nbs_mapping_confidence": confidence,
                "nbs_mapping_method": "pantone_supported_semantic_equivalent",
                "mapping_source": validation_workbook.name,
                "pantone_candidate": validation.get("Recommended Pantone candidate") or validation["Pantone equivalent"],
                "validating_color": validation.get("Actual validating color", ""),
                "source_validation_url": validation.get("Source URL") or validation["Source article URL"],
                "pantone_url": validation.get("Pantone URL") or validation["Pantone/reference URL"],
                "validation_status": validation_status,
                "evaluator_review_status": "pending_4_evaluator_review",
                "mapping_notes": (
                    "Pantone-supported semantic equivalent; not an exact spectral Pantone-to-NBS conversion."
                ),
            }
        )

    output_row.update(fields)
    output_row["staging_stage"] = "stage_3"
    output_row["staging_status"] = "ss2025_nbs_validation_updated"
    output_rows.append(output_row)

output_fields = list(stage2_rows[0].keys()) + [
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
    "mapping_source",
    "pantone_candidate",
    "validating_color",
    "source_validation_url",
    "pantone_url",
    "validation_status",
    "evaluator_review_status",
    "mapping_notes",
]

with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

from collections import Counter
print(f"source_rows={len(stage2_rows)}")
print(f"mapping_status={dict(Counter(row['nbs_mapping_status'] for row in output_rows))}")
print(f"validation_rows_applied={sum(bool(row['mapping_source']) and 'Additional Color Validation' in row['mapping_source'] for row in output_rows)}")
print(f"output={output_path}")
