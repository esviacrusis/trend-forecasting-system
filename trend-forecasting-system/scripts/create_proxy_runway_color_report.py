from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from train_trend_model import add_proxy_label, get_connection
from model_pipeline_common import load_engineered_features


RUN_ID = "bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"
OUT = Path("files/spring2025_runway_color_impact_proxy_report_20261201.docx")
BLUE = RGBColor(46, 116, 181)
NAVY = RGBColor(31, 77, 120)
GRAY = RGBColor(89, 89, 89)
LIGHT = "F2F4F7"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_widths(table, widths):
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def style_table(table, header=True, font_size=9.2):
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            if header and r_idx == 0:
                set_cell_shading(cell, LIGHT)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(font_size)
                    if header and r_idx == 0:
                        run.bold = True
                        run.font.color.rgb = NAVY


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    run = p.add_run(text)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p


def add_metadata(doc, rows):
    table = doc.add_table(rows=0, cols=2)
    for label, value in rows:
        cells = table.add_row().cells
        cells[0].text = label
        cells[1].text = value
        cells[0].paragraphs[0].runs[0].bold = True
        cells[0].paragraphs[0].runs[0].font.color.rgb = NAVY
    set_table_widths(table, [1.45, 5.05])
    style_table(table, header=False, font_size=10)
    for row in table.rows:
        set_cell_shading(row.cells[0], LIGHT)
    return table


def add_callout(doc, text):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    cell.text = text
    set_cell_shading(cell, "EAF2F8")
    set_table_widths(table, [6.5])
    style_table(table, header=False, font_size=10)
    table.rows[0].cells[0].paragraphs[0].runs[0].bold = True
    return table


def main():
    with get_connection() as conn:
        df = load_engineered_features(conn, run_id=RUN_ID)
    labeled = add_proxy_label(df)
    high = labeled[labeled["is_high_impact"] == 1].sort_values("proxy_score", ascending=False)
    runway = labeled.sort_values(["runway_prominence_score", "runway_looks_with_color"], ascending=False).head(10)
    importance = {
        "Runway prominence": 0.2587,
        "Persistence": 0.2288,
        "Runway look count": 0.2254,
        "Instagram engagement": 0.1681,
        "Twitter engagement": 0.0907,
        "Velocity": 0.0251,
        "Google Trends average": 0.0022,
        "Time to peak": 0.0010,
    }

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1
    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, NAVY, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)

    header = section.header.paragraphs[0]
    header.text = "Trend Forecasting System  |  Proxy Runway Color Report"
    header.runs[0].font.size = Pt(9)
    header.runs[0].font.color.rgb = GRAY
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.text = "Spring/Summer 2025  |  Proxy baseline  |  2026-12-01"
    footer.runs[0].font.size = Pt(9)
    footer.runs[0].font.color.rgb = GRAY

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(4)
    run = title.add_run("SPRING 2025 RUNWAY COLOR IMPACT REPORT")
    run.font.name = "Calibri"
    run.font.size = Pt(23)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    sr = subtitle.add_run("Proxy-model ranking from the Trends-enabled engineered-feature run")
    sr.font.size = Pt(13)
    sr.font.color.rgb = GRAY

    add_metadata(doc, [
        ("Feature run", RUN_ID),
        ("Season / year", "Spring 2025"),
        ("Feature window", "2024-08-01 through 2024-11-30"),
        ("Training rows", "80 runway color contexts"),
        ("Target definition", "Top 30% composite proxy score"),
        ("Status", "MVP baseline; not final outcome validation"),
    ])
    doc.add_paragraph()
    add_callout(doc, "Key finding: 24 of 80 runway color contexts were classified as high-impact candidates by the composite proxy. This is a model-generated prioritization, not confirmation of commercial success.")

    add_heading(doc, "1. Executive summary", 1)
    doc.add_paragraph(
        "The proxy model combines runway prominence, runway look count, social engagement, platform coverage, velocity, persistence, and limited Google Trends information. It identifies candidate colors for further validation with editorial ground truth and retail adoption data."
    )
    doc.add_paragraph(
        "The highest-ranked candidate is Black (NBS 267), followed by Brownish pink (NBS 33), Medium gray (NBS 265), Light gray (NBS 264), and Yellowish gray (NBS 93)."
    )

    add_heading(doc, "2. Proxy model results", 1)
    summary = doc.add_table(rows=1, cols=3)
    for cell, text in zip(summary.rows[0].cells, ["Measure", "Result", "Interpretation"]):
        cell.text = text
    for label, result, interpretation in [
        ("High-impact candidates", "24 of 80", "Top 30% by composite proxy score"),
        ("Non-high-impact candidates", "56 of 80", "Below the proxy threshold"),
        ("Google Trends coverage", "3 of 80", "Only three runway colors matched the Trends source"),
        ("Editorial / retail labels", "Not used", "Validation-side outcomes remain separate"),
        ("Time-based holdout", "Not available", "Only Spring 2025 is present"),
    ]:
        cells = summary.add_row().cells
        for cell, text in zip(cells, [label, result, interpretation]):
            cell.text = text
    set_table_widths(summary, [1.85, 1.25, 3.4])
    style_table(summary)

    add_heading(doc, "3. High-impact NBS color candidates", 1)
    doc.add_paragraph("These 24 colors exceeded the proxy threshold. The ranking is ordered by composite proxy score.")
    table = doc.add_table(rows=1, cols=6)
    for cell, text in zip(table.rows[0].cells, ["Rank", "NBS ID", "Color name", "Proxy score", "Runway prominence", "Looks"]):
        cell.text = text
    for rank, (_, row) in enumerate(high.iterrows(), 1):
        cells = table.add_row().cells
        vals = [
            str(rank), str(int(row["color_id"])), str(row["color_name"]),
            f"{row['proxy_score']:.4f}", f"{row['runway_prominence_score']:.3f}",
            str(int(row["runway_looks_with_color"])),
        ]
        for cell, text in zip(cells, vals):
            cell.text = text
    set_table_widths(table, [0.45, 0.65, 2.55, 0.85, 1.1, 0.55])
    style_table(table, font_size=8.8)

    add_heading(doc, "4. Runway-only prominence view", 1)
    doc.add_paragraph("This separate view ranks colors only by runway prominence and look count. It should not be confused with the composite proxy ranking.")
    table2 = doc.add_table(rows=1, cols=5)
    for cell, text in zip(table2.rows[0].cells, ["Rank", "NBS ID", "Color name", "Prominence", "Looks"]):
        cell.text = text
    for rank, (_, row) in enumerate(runway.iterrows(), 1):
        cells = table2.add_row().cells
        vals = [str(rank), str(int(row["color_id"])), str(row["color_name"]), f"{row['runway_prominence_score']:.3f}", str(int(row["runway_looks_with_color"]))]
        for cell, text in zip(cells, vals):
            cell.text = text
    set_table_widths(table2, [0.55, 0.75, 3.4, 1.0, 0.8])
    style_table(table2)

    add_heading(doc, "5. Model feature importance", 1)
    doc.add_paragraph("The Random Forest artifact reports the following relative feature importance values:")
    imp = doc.add_table(rows=1, cols=2)
    for cell, text in zip(imp.rows[0].cells, ["Feature", "Importance"]):
        cell.text = text
    for name, value in importance.items():
        cells = imp.add_row().cells
        cells[0].text = name
        cells[1].text = f"{value:.4f}"
    set_table_widths(imp, [4.9, 1.6])
    style_table(imp)
    doc.add_paragraph("Google Trends has low observed importance in this run because only 3 of 80 rows contain Google Trends values. This should not be interpreted as evidence that Google Trends lacks predictive value.")

    add_heading(doc, "6. Limitations and next validation step", 1)
    add_bullet(doc, "The proxy target is generated from the same engineered-feature data and is not editorial ground truth or retail adoption.")
    add_bullet(doc, "The model was trained on one season/year, so no time-based holdout metrics were available.")
    add_bullet(doc, "Google Trends coverage is limited to 13 source colors and matched only 3 of the 80 runway contexts.")
    add_bullet(doc, "The 24 high-impact colors are candidates for validation, not confirmed commercial winners.")
    add_bullet(doc, "The next validation step is to link these colors to editorial ground truth and retail adoption before final model evaluation.")

    add_heading(doc, "7. Traceability", 1)
    doc.add_paragraph("Source engineered-feature run: " + RUN_ID)
    doc.add_paragraph("Proxy model artifact: artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib")
    doc.add_paragraph("Model version: model3_rf_proxylabel_v2")
    doc.add_paragraph("Canonical color reference: NBS-aligned color_canonical identifiers")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
