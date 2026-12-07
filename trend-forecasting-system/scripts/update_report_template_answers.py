from __future__ import annotations

import copy
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
ET.register_namespace("w", W)

SOURCE = Path("/Users/eric/Downloads/Report_Template_Eric_AI_Analytics_12062026.docx")
OUTPUT = Path("files/Report_Template_Eric_AI_Analytics_12062026_updated.docx")


def text_run(text: str, *, bold: bool = False) -> ET.Element:
    p = ET.Element(f"{{{W}}}p")
    r = ET.SubElement(p, f"{{{W}}}r")
    rpr = ET.SubElement(r, f"{{{W}}}rPr")
    color = ET.SubElement(rpr, f"{{{W}}}color")
    color.set(f"{{{W}}}val", "000000")
    highlight = ET.SubElement(rpr, f"{{{W}}}highlight")
    highlight.set(f"{{{W}}}val", "yellow")
    if bold:
        ET.SubElement(rpr, f"{{{W}}}b")
    t = ET.SubElement(r, f"{{{W}}}t")
    t.text = text
    return p


def main() -> None:
    with zipfile.ZipFile(SOURCE, "r") as zin:
        document_xml = zin.read("word/document.xml")
        root = ET.fromstring(document_xml)
        tables = root.findall(".//w:body/w:tbl", NS)
        if len(tables) < 2:
            raise RuntimeError("Expected the template answer table was not found")
        answer_cell = tables[1].find("./w:tr/w:tc", NS)
        if answer_cell is None:
            raise RuntimeError("Expected answer cell was not found")

        updated = [
            "UPDATED ANSWER — 2026-12-06",
            "The model predicts the probability that a runway color will receive later editorial adoption, using pre-forecast engineered signals from Vogue runway prominence and look counts, Instagram and Twitter/X engagement, social velocity and persistence, and Google Trends measures where available.",
            "For the corrected SS2026 canonical-NBS evaluation set, 63 colors were eligible: 21 were later confirmed in editorial coverage and 42 were not. The model predicted all 63 as negative at the 0.50 threshold because every probability was below 0.50. Accuracy was 66.67%, equal to the majority-negative baseline; positive recall and F1 were 0. ROC-AUC was 0.494898, while Top-7 precision was 57.14% and Top-10 precision was 50.00%.",
            "The main weakness was limited positive-class discrimination and incomplete evidence coverage: 22 canonical NBS groups had conflicting labels, 13 had no matching prediction, Google Trends was sparse, and the evaluation covered one season. The result was therefore validated for descriptive review only, not production deployment.",
        ]
        for line in updated:
            answer_cell.append(text_run(line, bold=line.startswith("UPDATED ANSWER")))

        new_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = new_xml if item.filename == "word/document.xml" else zin.read(item.filename)
                zout.writestr(item, data)
    print(OUTPUT)


if __name__ == "__main__":
    main()
