from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


OUT = "aws_elastic_beanstalk_deployment_guide.docx"
BLUE = "2E74B5"
DARK = "1F4D78"
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F4F6F9"
MUTED = "5B6573"
RED = "9B1C1C"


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


def set_table_borders(table, color="C9D2DC", size="6"):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        el = borders.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), size)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)


def set_fixed_widths(table, widths):
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_run_font(run, name="Calibri", size=11, color="000000", bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.18)
    p.paragraph_format.right_indent = Inches(0.18)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.05
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F1F3F5")
    pPr.append(shd)
    r = p.add_run(text)
    set_run_font(r, name="Courier New", size=9.5, color="202124")
    return p


def add_callout(doc, label, text, fill=LIGHT_GRAY, color="000000"):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_fixed_widths(table, [9360])
    set_table_borders(table, color="D5DDE6", size="6")
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(label + " ")
    set_run_font(r, size=10.5, color=color, bold=True)
    r = p.add_run(text)
    set_run_font(r, size=10.5, color=color)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run(text)
    set_run_font(r)
    return p


def add_step(doc, number, title, body):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"Step {number}. {title}")
    set_run_font(r, size=12.5, color=DARK, bold=True)
    p2 = doc.add_paragraph(body)
    p2.paragraph_format.space_after = Pt(6)
    p2.paragraph_format.line_spacing = 1.25
    for run in p2.runs:
        set_run_font(run)


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.85)
section.bottom_margin = Inches(0.8)
section.left_margin = Inches(1)
section.right_margin = Inches(1)
section.header_distance = Inches(0.35)
section.footer_distance = Inches(0.35)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.25
for name, size, color, before, after in [
    ("Heading 1", 16, BLUE, 18, 10),
    ("Heading 2", 13, BLUE, 14, 7),
    ("Heading 3", 12, DARK, 10, 5),
]:
    s = styles[name]
    s.font.name = "Calibri"
    s._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    s._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    s.font.size = Pt(size)
    s.font.color.rgb = RGBColor.from_string(color)
    s.font.bold = True
    s.paragraph_format.space_before = Pt(before)
    s.paragraph_format.space_after = Pt(after)
    s.paragraph_format.keep_with_next = True

header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr = header.add_run("Trend Forecasting System  |  AWS Deployment Guide")
set_run_font(hr, size=8.5, color=MUTED)

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
fr = footer.add_run("Elastic Beanstalk deployment reference")
set_run_font(fr, size=8.5, color=MUTED)

title = doc.add_paragraph()
title.paragraph_format.space_before = Pt(18)
title.paragraph_format.space_after = Pt(4)
r = title.add_run("Deploying app.py to AWS Elastic Beanstalk")
set_run_font(r, size=24, color="0B2545", bold=True)
subtitle = doc.add_paragraph()
subtitle.paragraph_format.space_after = Pt(18)
r = subtitle.add_run("A project-specific deployment guide for the Streamlit trend forecasting dashboard")
set_run_font(r, size=12.5, color=MUTED, italic=True)

add_callout(doc, "Recommended path:", "Deploy app.py as a Streamlit web process using an Elastic Beanstalk Procfile. Keep database and AWS credentials in Elastic Beanstalk environment properties, never in GitHub.", fill=LIGHT_BLUE, color=DARK)

doc.add_heading("What will be deployed", level=1)
doc.add_paragraph("This guide deploys the Streamlit dashboard in app.py. The dashboard reads data from PostgreSQL through db.py and config.py. It does not train the model during startup; model training remains a separate operation run with build_model_predictions.py.")

doc.add_heading("Project files needed", level=2)
for item in [
    "app.py — Streamlit entrypoint",
    "db.py and config.py — database connection code",
    "requirements.txt — Python dependencies",
    "Procfile — Elastic Beanstalk web-process command",
]:
    add_bullet(doc, item)

doc.add_heading("Before deploying", level=1)
add_step(doc, 1, "Clean the local .env file", "Remove the malformed lines reported by python-dotenv, including the unrelated text around lines 18 and 23. Every non-comment line must be a KEY=VALUE assignment.")
add_code(doc, "DB_HOST=your-database-host\nDB_NAME=your-database-name\nDB_USER=your-database-user\nDB_PASSWORD=your-database-password\nDB_PORT=5432\nAWS_ACCESS_KEY_ID=your-access-key\nAWS_SECRET_ACCESS_KEY=your-secret-key\nAWS_DEFAULT_REGION=us-east-1\nAWS_BUCKET_NAME=your-bucket")

add_step(doc, 2, "Protect credentials", "Confirm that .env is ignored by Git. Rotate the database password before making the repository public because train_trend_model.py contains a database password directly in its source code.")
add_callout(doc, "Security warning:", "Do not commit .env, AWS access keys, database passwords, or secrets.toml. Prefer an Elastic Beanstalk instance role for S3 access instead of long-lived AWS access keys when possible.", fill="FFF4E5", color="7A5A00")

add_step(doc, 3, "Test the dashboard locally", "Run Streamlit from the project root. Do not run python app.py; that produces bare-mode warnings and does not start the normal Streamlit server.")
add_code(doc, "streamlit run app.py")

doc.add_heading("Create the Elastic Beanstalk startup file", level=1)
doc.add_paragraph("Create a file named exactly Procfile, with no file extension, in the repository root. It tells Elastic Beanstalk to keep Streamlit running and listen on the port assigned by AWS.")
add_code(doc, "web: streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true")

doc.add_heading("Deploy with the EB CLI", level=1)
add_step(doc, 1, "Initialize the project", "From the project directory, configure the AWS region and Python platform.")
add_code(doc, "eb init\n# Select your AWS region\n# Select the Python platform\n# Select a current Python version")
add_step(doc, 2, "Create the environment", "Create a single-instance environment for initial testing. You can add load balancing and autoscaling later.")
add_code(doc, "eb create trend-forecasting-env")
add_step(doc, 3, "Set environment variables", "Use the Elastic Beanstalk console under Environment → Configuration → Environment properties, or set them with the CLI. The values below are placeholders; replace them with your actual values.")
add_code(doc, "eb setenv DB_HOST=your-host DB_NAME=your-db DB_USER=your-user DB_PASSWORD=your-password DB_PORT=5432 AWS_DEFAULT_REGION=us-east-1 AWS_BUCKET_NAME=your-bucket")
doc.add_paragraph("If your application needs AWS access keys, add AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY through the console or a secure secrets workflow. Do not place them in the Procfile or source files.")
add_step(doc, 4, "Deploy the source", "Elastic Beanstalk installs packages from requirements.txt and starts the Procfile web process.")
add_code(doc, "eb deploy\neb open")

doc.add_heading("Configure PostgreSQL access", level=1)
doc.add_paragraph("The Elastic Beanstalk EC2 instance must be able to reach the PostgreSQL database. If the database is on Amazon RDS, update the RDS security group to allow TCP port 5432 from the Elastic Beanstalk instance security group. Keep sslmode=require, which is already configured in config.py.")
add_callout(doc, "Avoid:", "Do not open PostgreSQL port 5432 to 0.0.0.0/0 unless it is a temporary, tightly controlled test. A security-group-to-security-group rule is safer.", fill="FDECEC", color=RED)

doc.add_heading("Common problems", level=1)
table = doc.add_table(rows=1, cols=2)
table.alignment = WD_TABLE_ALIGNMENT.LEFT
set_fixed_widths(table, [3000, 6360])
set_table_borders(table)
headers = ["Symptom", "Likely fix"]
for cell, text in zip(table.rows[0].cells, headers):
    set_cell_shading(cell, LIGHT_BLUE)
    p = cell.paragraphs[0]
    r = p.add_run(text)
    set_run_font(r, size=10.5, color=DARK, bold=True)
for symptom, fix in [
    ("Application failed to start", "Check the Procfile spelling and confirm that streamlit is in requirements.txt."),
    ("Missing required environment variable", "Add all DB_* and AWS_* values required by Config.from_env()."),
    ("Database connection refused", "Check the database host, port 5432, SSL settings, and security-group rules."),
    ("python-dotenv parse warning", "Remove unrelated text from .env; use comments beginning with # for notes."),
    ("502 Bad Gateway", "Review Elastic Beanstalk logs and confirm Streamlit is listening on $PORT and 0.0.0.0."),
]:
    cells = table.add_row().cells
    for cell, text in zip(cells, [symptom, fix]):
        p = cell.paragraphs[0]
        r = p.add_run(text)
        set_run_font(r, size=10)

doc.add_heading("Useful diagnostic commands", level=1)
add_code(doc, "eb status\neb logs\neb health\neb open")

doc.add_heading("Deployment checklist", level=1)
for item in [
    "Procfile exists in the repository root and starts with web:",
    "requirements.txt includes streamlit and psycopg2-binary",
    ".env is not committed to GitHub",
    "Elastic Beanstalk environment properties contain the required DB_* variables",
    "PostgreSQL security group allows the Elastic Beanstalk instance to connect on port 5432",
    "The dashboard works locally with streamlit run app.py",
    "Database credentials and the hardcoded password in train_trend_model.py have been rotated or removed",
]:
    add_bullet(doc, item)

doc.add_heading("Official references", level=1)
refs = [
    "AWS Elastic Beanstalk Python platform: https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-container.html",
    "AWS Procfile configuration: https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/python-configuration-procfile.html",
    "Streamlit Docker/server options: https://docs.streamlit.io/deploy/tutorials/docker",
]
for ref in refs:
    add_bullet(doc, ref)

doc.save(OUT)
print(OUT)
