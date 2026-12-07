from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from pathlib import Path


OUT = Path("docs/Chapter 3 Part 1 ML Training Measurements and Validation Version 1.0 2026-12-04.docx")

BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "0B2545"
GRAY = "555555"
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"
CALLOUT = "F4F6F9"
WHITE = "FFFFFF"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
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


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if edge in kwargs:
            tag = "w:" + edge
            element = borders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                borders.append(element)
            for key in ["val", "sz", "space", "color"]:
                if key in kwargs[edge]:
                    element.set(qn("w:" + key), str(kwargs[edge][key]))


def set_run_font(run, name="Calibri", size=11, color=None, bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_para(p, before=0, after=6, line=1.25, alignment=None, keep_with_next=False):
    fmt = p.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line
    fmt.keep_with_next = keep_with_next
    if alignment is not None:
        p.alignment = alignment


def add_text(doc, text, bold=False, italic=False, color=None, size=11, after=6, before=0):
    p = doc.add_paragraph()
    set_para(p, before=before, after=after)
    r = p.add_run(text)
    set_run_font(r, size=size, color=color or "000000", bold=bold, italic=italic)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    # The style carries the appearance; apply font explicitly for renderer consistency.
    set_run_font(r, size={1: 16, 2: 13, 3: 12}[level], color=BLUE if level < 3 else DARK_BLUE, bold=True)
    return p


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    set_para(p, after=4, line=1.25)
    r = p.add_run(text)
    set_run_font(r, size=11, color="000000")
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style="List Number")
    set_para(p, after=4, line=1.25)
    r = p.add_run(text)
    set_run_font(r, size=11, color="000000")
    return p


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    table.allow_autofit = False
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].width = Inches(widths[i])
        hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(hdr[i], LIGHT_BLUE)
        set_cell_margins(hdr[i])
        set_cell_border(hdr[i], top={"val":"single","sz":"4","color":"B7C7D9"}, bottom={"val":"single","sz":"4","color":"B7C7D9"}, left={"val":"single","sz":"4","color":"D5DCE5"}, right={"val":"single","sz":"4","color":"D5DCE5"})
        p = hdr[i].paragraphs[0]
        set_para(p, after=0, line=1.0)
        r = p.add_run(h)
        set_run_font(r, size=9.5, color=INK, bold=True)
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].width = Inches(widths[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cells[i])
            if ridx % 2 == 1:
                set_cell_shading(cells[i], "FAFBFC")
            set_cell_border(cells[i], top={"val":"single","sz":"4","color":"D5DCE5"}, bottom={"val":"single","sz":"4","color":"D5DCE5"}, left={"val":"single","sz":"4","color":"D5DCE5"}, right={"val":"single","sz":"4","color":"D5DCE5"})
            p = cells[i].paragraphs[0]
            set_para(p, after=0, line=1.08)
            r = p.add_run(str(value))
            set_run_font(r, size=9.5, color="000000")
    # Fixed table geometry.
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), "9360")
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(round(width * 1440)))
        grid.append(col)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_callout(doc, label, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_shading(cell, CALLOUT)
    set_cell_margins(cell, top=120, start=180, bottom=120, end=180)
    set_cell_border(cell, left={"val":"single","sz":"18","color":BLUE}, top={"val":"single","sz":"4","color":"D9E1EA"}, bottom={"val":"single","sz":"4","color":"D9E1EA"}, right={"val":"single","sz":"4","color":"D9E1EA"})
    p = cell.paragraphs[0]
    set_para(p, after=0, line=1.2)
    r = p.add_run(label + ": ")
    set_run_font(r, size=10.5, color=INK, bold=True)
    r = p.add_run(text)
    set_run_font(r, size=10.5, color="000000")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def configure_styles(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25
    for level, size, color, before, after in [(1,16,BLUE,18,10),(2,13,BLUE,14,7),(3,12,DARK_BLUE,10,5)]:
        s = doc.styles[f"Heading {level}"]
        s.font.name = "Calibri"
        s._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        s._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.color.rgb = RGBColor.from_string(color)
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(after)
        s.paragraph_format.line_spacing = 1.0


def main():
    doc = Document()
    configure_styles(doc)
    section = doc.sections[0]
    # Quiet running header and footer.
    hp = section.header.paragraphs[0]
    set_para(hp, after=0, line=1.0)
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hp.add_run("Chapter 3 · Part 1 | ML Training Measurements")
    set_run_font(r, size=8.5, color=GRAY)
    fp = section.footer.paragraphs[0]
    set_para(fp, after=0, line=1.0)
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = fp.add_run("Version 1.0 · 2026-12-04")
    set_run_font(r, size=8.5, color=GRAY)

    p = doc.add_paragraph()
    set_para(p, before=8, after=4, line=1.0)
    r = p.add_run("TECHNICAL DOCUMENTATION")
    set_run_font(r, size=10, color=BLUE, bold=True)
    p = doc.add_paragraph()
    set_para(p, after=4, line=1.0)
    r = p.add_run("Chapter 3 — Part 1")
    set_run_font(r, size=24, color=INK, bold=True)
    p = doc.add_paragraph()
    set_para(p, after=14, line=1.0)
    r = p.add_run("ML Training Measurements and Validation Requirements")
    set_run_font(r, size=15, color=GRAY)

    add_table(doc, ["Document control", "Value"], [
        ("Version", "1.0"),
        ("Date", "2026-12-04"),
        ("Status", "Active technical documentation"),
        ("Scope", "SS2025 editorial and retail outcome-based model training"),
    ], [1.6, 4.9])
    add_callout(doc, "Key conclusion", "The measurement framework includes F1, ROC-AUC, PR-AUC, a confusion matrix on a true holdout, and time-based validation metrics. The current SS2025 retail run does not report those validation metrics because it has only one season and no valid holdout period.")

    add_heading(doc, "1. Purpose", 1)
    add_text(doc, "This document defines the measurements that must be recorded when training and validating the SS2025 editorial, retail, or future outcome-based machine-learning models. It separates training-data measurements, model-training measurements, holdout-validation measurements, and model-lineage measurements.")

    add_heading(doc, "2. Required training measurements", 1)
    add_text(doc, "Every model-training run must record the following items:")
    add_table(doc, ["Measurement", "Purpose"], [
        ("Training row count", "Documents the size of the modeling sample."),
        ("Positive-label count", "Documents the number of 1 outcomes."),
        ("Negative-label count", "Documents the number of 0 outcomes."),
        ("NULL/excluded count", "Documents rows not used for training."),
        ("Target name", "Identifies the outcome being predicted."),
        ("Target policy version", "Identifies how labels were created."),
        ("Feature run ID", "Links training to one engineered-feature run."),
        ("Feature and outcome windows", "Confirms pre-forecast inputs and post-forecast labels."),
        ("Feature columns", "Identifies the exact predictors used."),
        ("NBS reference version", "Preserves color-standard lineage."),
        ("Model type and version", "Identifies the estimator and implementation."),
        ("Hyperparameters and random seed", "Supports reproducibility."),
        ("Artifact path", "Identifies the saved model artifact."),
    ], [2.15, 4.35])

    add_heading(doc, "3. Required classification measurements", 1)
    add_text(doc, "When a valid holdout or cross-validation design exists, record these metrics and identify the evaluation split on which each was calculated:")
    add_table(doc, ["Metric", "Interpretation"], [
        ("Accuracy", "Overall share of correct predictions."),
        ("Precision", "Reliability of positive predictions."),
        ("Recall", "Share of actual positives detected."),
        ("F1 score", "Harmonic balance of precision and recall."),
        ("ROC-AUC", "Ranking discrimination across thresholds."),
        ("PR-AUC", "Positive-class performance, especially with imbalance."),
        ("Confusion matrix", "True positives, true negatives, false positives, and false negatives."),
        ("Balanced accuracy", "Class-balanced correctness."),
        ("Calibration", "Whether predicted probabilities reflect observed frequencies."),
        ("Time-based validation metrics", "Performance when training on earlier periods and testing on a later period."),
    ], [2.15, 4.35])
    add_callout(doc, "Interpretation rule", "Training-set metrics are not treated as evidence of generalization. The strongest evidence comes from a true, temporally appropriate holdout or multi-season evaluation.")

    add_heading(doc, "4. Feature and explainability measurements", 1)
    add_text(doc, "The training record should also retain:")
    for item in [
        "Feature-importance values.",
        "Feature missingness or zero-fill rates.",
        "Signal coverage by source.",
        "Social-media and Google Trends availability.",
        "NBS color coverage.",
        "Class distribution by season.",
        "Excluded or unresolved records.",
    ]:
        add_bullet(doc, item)
    add_text(doc, "Feature importance is descriptive. It is not a causal effect and must not be interpreted as proof that a signal causes adoption or editorial coverage.")

    add_heading(doc, "5. Current SS2025 retail model record", 1)
    add_table(doc, ["Measurement", "Current result"], [
        ("Target", "retail_adoption_label"),
        ("Training rows", "80"),
        ("Positive labels", "40"),
        ("Negative labels", "40"),
        ("NULL labels used", "0"),
        ("Feature run", "bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"),
        ("Feature window", "2024-08-01 through 2024-11-30"),
        ("Retail outcome window", "2025-01-01 through 2025-07-31"),
        ("Model version", "model4_rf_retail_adoption_v1"),
        ("Artifact", "artifacts/trend_model_retail_ss2025_20261204.joblib"),
        ("Holdout design", "None; one season only"),
        ("F1", "Not available"),
        ("ROC-AUC", "Not available"),
        ("PR-AUC", "Not available"),
        ("Holdout confusion matrix", "Not available"),
        ("Time-based validation metrics", "Not available"),
    ], [2.15, 4.35])

    add_heading(doc, "6. Why current performance metrics are unavailable", 1)
    add_text(doc, "The current dataset contains only SS2025. A time-based holdout requires at least one earlier season for training and a later season for testing. Accordingly, the current model artifact is a research artifact. In-sample metrics would overstate performance and are not treated as validation evidence.")

    add_heading(doc, "7. Future multi-season measurement plan", 1)
    for item in [
        "Train on earlier season(s).",
        "Hold out the later season as the final temporal test period.",
        "Calculate F1, ROC-AUC, PR-AUC, confusion matrix, accuracy, precision, recall, balanced accuracy, and calibration on the holdout.",
        "Report time-based validation metrics separately for editorial and retail targets.",
        "Compare against the proxy baseline.",
        "Report signal coverage and class balance by season.",
        "Preserve the model, feature, target, and NBS versions.",
    ]:
        add_number(doc, item)

    add_heading(doc, "8. Measurement boundaries", 1)
    for item in [
        "Retail labels measure assortment adoption presence, not sales demand or demand intensity.",
        "Editorial labels measure presence in the approved article universe, not universal editorial attention.",
        "Google Trends metrics are limited by sparse current coverage.",
        "Feature importance does not establish causality.",
        "A one-season model cannot demonstrate temporal generalization.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "9. Traceability", 1)
    add_table(doc, ["Reference", "Location"], [
        ("Retail model training report", "files/ch3_part1_stage1_ss2025_retail_model_training_20261204.md"),
        ("Retail model artifact", "artifacts/trend_model_retail_ss2025_20261204.joblib"),
        ("Editorial model artifact", "artifacts/trend_model_editorial_ss2025_20261204.joblib"),
        ("Proxy artifact", "artifacts/trend_model_proxy_bcd5e0bb_20261201.joblib"),
        ("Training code", "train_trend_model.py"),
    ], [2.15, 4.35])

    add_heading(doc, "Revision notation", 1)
    add_text(doc, "2026-12-04 — Defined the required ML training and validation measurements and recorded the current SS2025 availability limitations.")

    # Ensure no accidental blank trailing paragraph dominates the last page.
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
