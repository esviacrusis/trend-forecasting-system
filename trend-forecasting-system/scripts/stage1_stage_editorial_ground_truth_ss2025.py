import csv
import zipfile
import xml.etree.ElementTree as ET

source_path = "/Users/eric/Downloads/Editorial_Ground_Truth_Dataset_2.xlsx"
output_path = "files/stage1output_editorial_ground_truth_ss2025_raw_20261130.csv"

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

def column_name(cell_ref):
    return "".join(character for character in cell_ref if character.isalpha())

with zipfile.ZipFile(source_path) as workbook:
    shared_strings = []
    if "xl/sharedStrings.xml" in workbook.namelist():
        root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
        shared_strings = [
            "".join(text.text or "" for text in item.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"))
            for item in root.findall("m:si", NS)
        ]

    workbook_root = ET.fromstring(workbook.read("xl/workbook.xml"))
    relationships = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
    relationship_map = {item.attrib["Id"]: item.attrib["Target"] for item in relationships}

    sheet = next(
        item for item in workbook_root.findall("m:sheets/m:sheet", NS)
        if item.attrib["name"] == "Confirmed_Trending_Colors"
    )
    target = relationship_map[sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]]
    target = "xl/" + target.lstrip("/") if not target.startswith("xl/") else target
    sheet_root = ET.fromstring(workbook.read(target))

    raw_rows = []
    for row in sheet_root.findall("m:sheetData/m:row", NS):
        values = {}
        for cell in row.findall("m:c", NS):
            value = cell.find("m:v", NS)
            if value is None:
                text = ""
            elif cell.attrib.get("t") == "s":
                text = shared_strings[int(value.text)]
            else:
                text = value.text or ""
            values[column_name(cell.attrib["r"])] = text.strip()
        raw_rows.append((int(row.attrib["r"]), values))

headers = {
    "A": "year",
    "B": "season",
    "C": "source_color_text",
    "D": "description",
    "E": "publication",
    "F": "article_date",
    "G": "article_url",
    "H": "retrieval_status",
}

output_fields = [
    "source_row", "year", "season", "source_color_text", "description",
    "publication", "article_date", "article_url", "retrieval_status",
    "source_workbook", "source_sheet", "staging_status",
]

selected = []
for row_number, values in raw_rows:
    record = {field: values.get(column, "") for column, field in headers.items()}
    if record["year"] == "2025" and record["season"] == "SS2025":
        record.update({
            "source_row": row_number,
            "source_workbook": "Editorial_Ground_Truth_Dataset_2.xlsx",
            "source_sheet": "Confirmed_Trending_Colors",
            "staging_status": "raw_ss2025_extracted",
        })
        selected.append(record)

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(selected)

print(f"source_rows_selected={len(selected)} output={output_path}")
