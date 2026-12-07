"""Build docs/AWS_Lambda_Pipeline_Speaker_Notes.docx (speaker notes for the AWS Lambda data engineering and
computer vision work). Usage: .venv-aws/Scripts/python.exe scripts/make_speaker_notes_docx.py
"""
from __future__ import annotations

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Cm, Pt, RGBColor

from _common import PIPELINE_DIR, ensure_inside_pipeline

OUT = ensure_inside_pipeline(PIPELINE_DIR / "docs" / "AWS_Lambda_Pipeline_Speaker_Notes.docx")

DATA_SOURCES = [
    ("Source", "What it represents", "Volume", "Used for"),
    ("Instagram posts (captions, hashtags)", "How brands and fashion media talk about color",
     "18 accounts · 8,121 posts", "Color mentions in text"),
    ("Instagram apparel images", "Colors brands show in their own posts", "14,755 images",
     "Garment colors (computer vision)"),
    ("X (Twitter) posts", "Public and media conversation about fashion", "18 accounts · 44,313 posts",
     "Color mentions in text"),
    ("X apparel images", "Colors shared in fashion conversation", "14,957 images",
     "Garment colors (computer vision)"),
    ("Vogue Runway looks", "What designers propose each season (supply side)",
     "17 designers · 2,468 looks · SS2024, SS2025, FW2025", "Runway palettes per designer and season"),
    ("Color lexicon", "Color names and their variants (synonyms, slang)",
     "Old: 56 colors · new: 40 colors / 500 terms", "Naming colors in text (new lexicon: mapping pending)"),
    ("SegFormer-B2 clothes model", "Pre-trained clothing segmentation weights", "1 ONNX file",
     "Finding garment pixels"),
]

LAMBDAS = [
    ("Lambda", "Does", "Size"),
    ("capstone-lambda-text-colors", "Finds color words in captions, tweets and hashtags", "2 GB · 10 min"),
    ("capstone-lambda-image-colors", "Segments the garment, extracts its 5 main colors", "3 GB · 10 min · max 50 parallel"),
    ("capstone-lambda-weekly-aggregate", "Weekly color signals per platform and brand", "3 GB · 15 min"),
    ("capstone-lambda-season-aggregate", "Season color signals, incl. runway", "3 GB · 15 min"),
]

LIBRARIES = [
    ("Area", "Libraries"),
    ("Image loading, resizing", "Pillow"),
    ("Garment segmentation", "ONNX Runtime (SegFormer-B2), NumPy, Pillow"),
    ("Color science (CIELAB, k-means, CIEDE2000, naming)", "NumPy (own code, no OpenCV or scikit-learn)"),
    ("Text color matching", "Python standard library (regex), pandas"),
    ("Tables, aggregation", "pandas, NumPy"),
    ("AWS access (S3, Lambda, CloudWatch)", "boto3"),
    ("Infrastructure", "AWS SAM / CloudFormation, AWS CLI"),
    ("Database (read-only)", "psycopg 3"),
]

PROBLEMS = [
    ("Problem", "How we resolved it"),
    ("Background and skin colors mixed into garment colors",
     "Added SegFormer-B2 clothing segmentation; only clothing pixels are measured"),
    ("Old local mask dropped white and pastel clothes (brightness threshold)",
     "Replaced by segmentation; light garments are now kept"),
    ("ONNX Runtime had no wheel for the default Lambda Linux build",
     "Built the layer for newer Linux platforms (manylinux 2_28 / 2_34)"),
    ("Lambda layer size limit (250 MB)", "Pruned unused files (169 MB) and added a size check in the build"),
    ("Account limit of 10 parallel Lambdas", "Requested quota increase to 1,000; capped the image Lambda at 50"),
    ("Risk of runaway loops and cost", "No automatic S3 triggers, run monitor, $10 budget alert, 50-run cap"),
    ("A redeploy could silently remove the 50 cap", "Cap moved into config.json and applied on every deploy"),
    ("First full run interrupted while the method changed", "Discarded it; clean rerun under a new run ID (full-02)"),
    ("Is the cloud text step identical to local?", "Parity check: 100% identical results on 30 brands"),
    ("Vogue images have no post dates", "Added a season-level aggregation Lambda"),
    ("Vogue image count overestimated (4,948)", "Mask PNGs had been counted; real count 2,468; 4 wrong-season images excluded"),
    ("Black looked too dominant", "Audited pixels: mostly real black; shadows and navy also counted. Reported shades grouped"),
    ("Old color list used screen colors (e.g. navy, taupe)", "Exported raw detected colors with descriptive names; new lexicon mapping pending"),
    ("Color-list merging hid the raw detected colors", "Lambda now also saves raw clusters; verified results unchanged (9,483 rows)"),
    ("Not every color word is about clothing", "Added counts of posts with an apparel image and clothing wording"),
    ("New lexicon file not UTF-8 encoded", "Read with Windows-1252 encoding; file left unchanged"),
]

QA = [
    ("Why AWS Lambda instead of a laptop?",
     "Segmentation is slow on one CPU. Lambda runs 50 batches at once: Vogue in about 5 minutes, all ~32,000 "
     "images in about 2 hours, at low cost."),
    ("Why not average the whole image's color?",
     "Clothing covers only ~16% of a runway photo; background and skin would dominate."),
    ("Which model finds the clothes?",
     "SegFormer-B2 fine-tuned on clothing (Hugging Face mattmdjaga/segformer_b2_clothes), run with ONNX Runtime."),
    ("Is k-means machine learning?",
     "It is unsupervised clustering; no training needed. It groups garment pixels into 5 main colors."),
    ("Why CIELAB and CIEDE2000?",
     "CIELAB distances follow human perception; CIEDE2000 is the industry standard for color difference."),
    ("How do you know results are correct?",
     "Visual mask checks, a black-pixel audit, cloud-vs-local text parity, and identical results on rerun."),
    ("What does it cost?", "Well under $1 for Vogue; a $10 budget alert guards the account."),
    ("Is the original data safe?",
     "Yes. Separate bucket; the original is read-only; the database is read-only; local files untouched."),
    ("What are the main limitations?",
     "Shadows can split one fabric into two shades; the model license is research-only; lexicon mapping pending."),
    ("What happens next?",
     "Map colors to the new 40-color lexicon, merge shading clusters, compare runway vs. social, then forecasting."),
]


def table(doc: Document, rows: list[tuple[str, ...]]) -> None:
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            cell = t.cell(r, c)
            cell.text = text
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
                    run.bold = r == 0
    doc.add_paragraph()


def numbered(doc: Document, items: list[str]) -> None:
    """Explicit numbers: Word's 'List Number' style would continue numbering across sections."""
    for i, item in enumerate(items, start=1):
        p = doc.add_paragraph(f"{i}.\t{item}")
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
        p.paragraph_format.space_after = Pt(2)


def say(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run("Say: ")
    run.bold = True
    run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
    p.add_run(text).italic = True


def build() -> Document:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    doc.add_heading("AWS Lambda Pipeline: Data Engineering & Computer Vision", 0)
    doc.add_paragraph("AI Powered Fashion Color Trend Forecasting · TEAM SAKÉ · Speaker notes")

    doc.add_heading("1. Overview", 1)
    numbered(doc, [
        "Goal: measure which colors appear in fashion text and on garments, per brand, week and season.",
        "Three sources: Instagram, X (Twitter), Vogue Runway.",
        "Everything runs serverless on AWS Lambda, separate from the original data.",
    ])
    say(doc, "We turn posts and photos into color numbers we can track over time and compare across sources.")

    doc.add_heading("2. Data sources", 1)
    table(doc, DATA_SOURCES)
    numbered(doc, [
        "Social text = what people say about color.",
        "Social images = what colors people actually show.",
        "Runway = what designers propose.",
        "Output feeds: weekly time series (forecasting) and season comparisons (runway vs. social).",
    ])

    doc.add_heading("3. AWS pipeline", 1)
    doc.add_heading("3.1 Building blocks", 2)
    numbered(doc, [
        "S3 bucket capstone-lambda-104044935482: inputs/, results/<run_id>/, tmp/.",
        "Original bucket: read-only copy source (clone-capstone/).",
        "Two CloudFormation stacks: foundation (bucket) and pipeline (Lambdas, role, layer, logs, budget).",
        "One Lambda layer: NumPy, pandas, Pillow, ONNX Runtime.",
    ])
    doc.add_heading("3.2 Lambda functions", 2)
    table(doc, LAMBDAS)
    doc.add_heading("3.3 Flow", 2)
    numbered(doc, [
        "Upload: posts as compressed CSV; images resized to 1,024 px with an index per brand (resumable).",
        "Text Lambda: one call per platform × brand (36 calls).",
        "Image Lambda: batches of 20 images, up to 50 in parallel.",
        "Weekly and season Lambdas: combine text and image results.",
        "Export: CSV sheets (e.g. Vogue colors per look and per designer-season).",
        "Monitor: checks invocations, errors and throttles against the expected count.",
    ])
    say(doc, "A local script starts each step; Lambdas read from S3, compute, and write results back to S3.")
    doc.add_heading("3.4 Results", 2)
    numbered(doc, [
        "Social images: 29,712 processed · 29,084 with a garment · 628 without · 0 failures (about 2 hours).",
        "Vogue: 2,468 looks · 2,466 with a garment · 0 failures · 129 batches (about 4–5 minutes).",
        "Cloud text results identical to local results.",
        "Rerun produced identical results (reproducible).",
    ])

    doc.add_heading("4. Techniques and methods", 1)
    doc.add_heading("4.1 Data engineering", 2)
    numbered(doc, [
        "Normalize posts to one schema; gzip CSV storage.",
        "Image index per brand; resumable, one-way upload.",
        "Fan-out: split work into batches, invoke in parallel.",
        "Idempotent: finished batches are skipped on rerun.",
        "Run IDs keep every run's results separate.",
        "Aggregation with zero-filled color tables (all colors, every period).",
    ])
    doc.add_heading("4.2 Text (color mentions)", 2)
    numbered(doc, [
        "Clean text: remove URLs, hashtags, mentions; lowercase; simple lemmatizing.",
        "Match 1–3 word phrases against the lexicon, longest first.",
        "Stop phrases skipped (\"red carpet\", \"black friday\").",
        "Ambiguous words (\"amber\", \"jade\") count only near a clothing word.",
        "Hashtags matched too (#butteryellow, #pinkdress).",
    ])
    doc.add_heading("4.3 Computer vision (garment colors)", 2)
    numbered(doc, [
        "Resize image to 512 px.",
        "SegFormer-B2 labels every pixel (18 classes).",
        "Keep clothing only: tops, skirts, pants, dresses, scarves.",
        "Skip images with under 2% clothing (\"no garment\").",
        "Convert pixels to CIELAB; k-means → 5 main colors and their share.",
        "Name colors: CIEDE2000 nearest name, or descriptive name from lightness/saturation/hue.",
        "Vogue: 8-color palette per designer and season (each look weighted equally).",
    ])
    doc.add_heading("4.4 Libraries", 2)
    table(doc, LIBRARIES)

    doc.add_heading("5. Safety and cost controls", 1)
    numbered(doc, [
        "Separate bucket: encrypted, versioned, private, HTTPS only.",
        "Least-privilege role; original bucket read-only.",
        "No automatic triggers, so no loops.",
        "Image Lambda capped at 50 parallel runs.",
        "$10 budget alert to the team.",
        "Run monitor after each run.",
    ])

    doc.add_heading("6. Problems and pitfalls, and how we resolved them", 1)
    table(doc, PROBLEMS)

    doc.add_heading("7. Limitations and next steps", 1)
    numbered(doc, [
        "Light and shadow can split one fabric into two shades → merge shading clusters.",
        "New 40-color lexicon has no hex values → map with cited reference hex values.",
        "Segmentation model license is research-only (fine for a capstone).",
        "Next: runway vs. social comparison by season, then sentiment, clustering and forecasting.",
    ])

    doc.add_heading("8. Likely questions and answers", 1)
    for i, (q, a) in enumerate(QA, start=1):
        p = doc.add_paragraph()
        p.add_run(f"Q{i}. {q}").bold = True
        doc.add_paragraph(a)
    return doc


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    build().save(OUT)
    print(f"saved {OUT}")


if __name__ == "__main__":
    main()
