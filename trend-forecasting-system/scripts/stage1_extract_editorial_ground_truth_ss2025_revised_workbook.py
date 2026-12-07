import csv
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET


source_path = Path(
    "/Users/eric/Downloads/Editorial_Trending_Colors_2023_2025_REVISED.xlsx"
)
output_path = Path(
    "files/stage1output_editorial_ground_truth_ss2025_revised_workbook_20261130.csv"
)
sheet_name = "Trending_Colors_by_Season"

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def read_sheet_rows(path: Path, requested_sheet: str):
    with ZipFile(path) as workbook:
        workbook_root = ET.fromstring(workbook.read("xl/workbook.xml"))
        relationship_root = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
        relationships = {
            item.attrib["Id"]: item.attrib["Target"]
            for item in relationship_root
        }

        shared_strings = []
        if "xl/sharedStrings.xml" in workbook.namelist():
            shared_root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
            for item in shared_root.findall("main:si", NS):
                shared_strings.append(
                    "".join(
                        text.text or ""
                        for text in item.iter(
                            "{%s}t" % NS["main"]
                        )
                    )
                )

        target = None
        for sheet in workbook_root.find("main:sheets", NS):
            if sheet.attrib["name"] == requested_sheet:
                rid = sheet.attrib["{%s}id" % NS["rel"]]
                target = relationships[rid]
                break
        if target is None:
            raise ValueError(f"Worksheet not found: {requested_sheet}")
        if not target.startswith("xl/"):
            target = "xl/" + target

        sheet_root = ET.fromstring(workbook.read(target))
        rows = []
        for row in sheet_root.findall(".//main:sheetData/main:row", NS):
            values = {}
            for cell in row.findall("main:c", NS):
                cell_ref = cell.attrib["r"]
                column = "".join(character for character in cell_ref if character.isalpha())
                value = cell.find("main:v", NS)
                text = "" if value is None else value.text or ""
                if cell.attrib.get("t") == "s" and text:
                    text = shared_strings[int(text)]
                elif cell.attrib.get("t") == "inlineStr":
                    text = "".join(
                        item.text or ""
                        for item in cell.iter("{%s}t" % NS["main"])
                    )
                values[column] = text
            rows.append((int(row.attrib["r"]), values))
        return rows


rows = read_sheet_rows(source_path, sheet_name)
headers = [
    "Year",
    "Season",
    "Magazine",
    "Publish Date",
    "Date Verified",
    "Trending Colours Named",
    "Article Title",
    "URL",
]

selected = []
for source_row_number, values in rows[1:]:
    row = {
        header: values.get(chr(65 + index), "")
        for index, header in enumerate(headers)
    }
    if row["Year"] == "2025.0" and row["Season"] == "Spring":
        row["source_file"] = source_path.name
        row["source_sheet"] = sheet_name
        row["source_row_number"] = str(source_row_number)
        row["staging_stage"] = "stage_1"
        row["staging_status"] = "ss2025_article_selected"
        selected.append(row)

output_fields = headers + [
    "source_file",
    "source_sheet",
    "source_row_number",
    "staging_stage",
    "staging_status",
]

if len(selected) != 6:
    raise ValueError(f"Expected 6 SS2025 article rows; found {len(selected)}")

output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(selected)

print(f"stage1_rows={len(selected)}")
print(f"unique_urls={len({row['URL'] for row in selected})}")
print(f"output={output_path}")
