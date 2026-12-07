"""HTML report mockup helpers for the Streamlit home page."""

from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import quote
import re
import zipfile

import pandas as pd
import streamlit as st

from assistant_queries import get_latest_forecasts, get_top_trending_colors


REPORT_TEMPLATE_ROOT = Path(__file__).parent / "docs" / "report_templates"
REPORT_TEMPLATES = {
    "overall": {
        "label": "Overall Spring/Summer 2027 trends",
        "title": "SS27 Fashion Trends Report",
        "filename": "The_Fashion_Agents_SS27_FashionTrends for 2027.docx",
        "concept": "New Heritage",
        "audience": "Apparel / Womenswear",
        "sections": ("Forecast development roadmap", "SS27 runway connections", "Shapes validation", "Color validation"),
    },
    "womenswear": {
        "label": "Women’s trends for 2027",
        "title": "SS27 Womenswear Trend Report",
        "filename": "The_Fashion_Agents_SS27_Womenswear Fashion Trends 2027.docx",
        "concept": "Utility Re-Coded",
        "audience": "Apparel / Womenswear",
        "sections": ("Forecast development", "SS27 runway connections", "Shapes validation", "Editorial direction"),
    },
    "menswear": {
        "label": "Men’s trends for 2027",
        "title": "SS27 Menswear Trend Report",
        "filename": "The_Fashion_Agents_SS27_Menswear_New_Heritage_AI_Mockup.docx",
        "concept": "New Heritage",
        "audience": "Apparel / Men",
        "sections": ("Forecast development roadmap", "Shapes validation", "Shape interpretation", "Color validation"),
    },
}


def get_report_template(template_key: str) -> dict:
    """Return configured Word reference metadata for a report type."""
    return REPORT_TEMPLATES.get(template_key, REPORT_TEMPLATES["overall"])


def _reference_available(template: dict) -> bool:
    return (REPORT_TEMPLATE_ROOT / template["filename"]).exists()


def _reference_excerpt(template: dict) -> str:
    """Read a short text excerpt from the selected DOCX for traceability."""
    path = REPORT_TEMPLATE_ROOT / template["filename"]
    if not path.exists():
        return "Reference document not found; using the configured fallback layout."
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml").decode("utf-8", errors="ignore")
        text = re.sub(r"</w:p>|</w:tc>", " ", xml)
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        excerpt = text[:340].strip()
        return escape(excerpt + ("…" if len(text) > 340 else ""))
    except (OSError, KeyError, zipfile.BadZipFile):
        return "Reference document could not be read; using the configured fallback layout."


def _safe(value, fallback="—") -> str:
    if value is None or pd.isna(value):
        return fallback
    return escape(str(value))


@st.cache_data(ttl=300)
def load_report_data() -> tuple[pd.DataFrame, pd.DataFrame, bool]:
    """Load report inputs; return mock rows if the database is unavailable."""
    try:
        forecasts = get_latest_forecasts(limit=8)
        trends = get_top_trending_colors(limit=8)
        if not forecasts.empty or not trends.empty:
            return forecasts, trends, False
    except Exception:
        pass

    forecasts = pd.DataFrame([
        {"color_name": "Clay", "season": "Spring/Summer", "year": 2027,
         "probability_high_impact": 0.86, "predicted_label": True,
         "adoption_curve": "Rising"},
        {"color_name": "Deep Indigo", "season": "Spring/Summer", "year": 2027,
         "probability_high_impact": 0.72, "predicted_label": True,
         "adoption_curve": "Early majority"},
        {"color_name": "Blue Fog", "season": "Spring/Summer", "year": 2027,
         "probability_high_impact": 0.58, "predicted_label": False,
         "adoption_curve": "Emerging"},
    ])
    trends = pd.DataFrame([
        {"color_name": "Clay", "total_mentions": 18420, "avg_sentiment": 0.74},
        {"color_name": "Deep Indigo", "total_mentions": 15380, "avg_sentiment": 0.68},
        {"color_name": "Blue Fog", "total_mentions": 9870, "avg_sentiment": 0.61},
    ])
    return forecasts, trends, True


def build_report_html(template_key: str = "overall", title: str | None = None, conversation: list[dict[str, str]] | None = None) -> str:
    template = get_report_template(template_key)
    forecasts, trends, is_mock = load_report_data()
    report_title = title or template["title"]
    generated_at = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    forecast_rows = "".join(
        "<tr>"
        f"<td>{_safe(row.color_name)}</td>"
        f"<td>{_safe(row.season)} {_safe(row.year)}</td>"
        f"<td><strong>{float(row.probability_high_impact) * 100:.1f}%</strong></td>"
        f"<td>{_safe(row.adoption_curve)}</td>"
        "</tr>"
        for row in forecasts.itertuples(index=False)
    ) or '<tr><td colspan="4">No forecast records available.</td></tr>'
    trend_rows = "".join(
        "<tr>"
        f"<td>{_safe(row.color_name)}</td>"
        f"<td>{int(row.total_mentions):,}</td>"
        f"<td>{float(row.avg_sentiment):.3f}</td>"
        "</tr>"
        for row in trends.itertuples(index=False)
    ) or '<tr><td colspan="3">No social-signal records available.</td></tr>'
    conversation_html = "".join(
        f'<div class="message"><span>{_safe(message.get("role", "assistant").title())}</span>'
        f'{_safe(message.get("content", ""))}</div>'
        for message in (conversation or [])[-6:]
    )
    mode_note = "Mock data is shown because the database was unavailable." if is_mock else "Generated from the latest available project data."
    reference_note = "Word reference loaded" if _reference_available(template) else "Word reference unavailable"
    section_cards = "".join(f"<li>{escape(section)}</li>" for section in template["sections"])

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(report_title)}</title>
<style>
body{{margin:0;background:#f4f6f8;color:#172033;font:15px/1.5 Inter,Arial,sans-serif}}
.wrap{{max-width:1050px;margin:0 auto;padding:48px 24px 72px}} .eyebrow{{letter-spacing:.14em;text-transform:uppercase;color:#64748b;font-size:12px;font-weight:700}}
h1{{font-size:42px;line-height:1.1;margin:10px 0}} h2{{margin-top:34px;font-size:21px}}
.meta{{color:#64748b;margin-bottom:28px}} .note{{background:#fff7ed;border-left:4px solid #f97316;padding:12px 16px;margin:18px 0;border-radius:6px}}
.card{{background:white;border:1px solid #e2e8f0;border-radius:14px;padding:22px;box-shadow:0 4px 18px #1720330d}}
table{{border-collapse:collapse;width:100%}} th,td{{padding:13px 12px;border-bottom:1px solid #e2e8f0;text-align:left}} th{{font-size:12px;text-transform:uppercase;color:#64748b;letter-spacing:.06em}}
.message{{padding:10px 0;border-bottom:1px solid #e2e8f0}} .message span{{display:block;color:#64748b;font-size:11px;text-transform:uppercase;font-weight:700;margin-bottom:3px}}
.footer{{color:#64748b;font-size:12px;margin-top:34px}}
</style></head><body><main class="wrap">
<div class="eyebrow">The Fashion Agents · {escape(template["audience"])}</div><h1>{escape(report_title)}</h1>
<div class="meta">Generated {generated_at} · {mode_note} · {reference_note}</div>
<section class="card"><h2>Report scope</h2><p><strong>{escape(template["label"])}</strong><br>Reference concept: {escape(template["concept"])}</p><p>This report follows the structure of the selected Word reference document and combines model forecast confidence with social-signal strength.</p><h3>Reference sections</h3><ul>{section_cards}</ul></section>
<section class="card"><h2>Executive summary</h2><p>The {escape(template["concept"])} direction is represented by the leading SS27 forecast colors below. These findings are directional and should be reviewed with the underlying evidence before making decisions.</p><p class="reference">Reference excerpt: {_reference_excerpt(template)}</p></section>
<h2>Forecast outlook</h2><section class="card"><table><thead><tr><th>Color</th><th>Season</th><th>High-impact probability</th><th>Adoption curve</th></tr></thead><tbody>{forecast_rows}</tbody></table></section>
<h2>Social signal snapshot</h2><section class="card"><table><thead><tr><th>Color</th><th>Total mentions</th><th>Average sentiment</th></tr></thead><tbody>{trend_rows}</tbody></table></section>
{f'<h2>Assistant context</h2><section class="card">{conversation_html}</section>' if conversation_html else ''}
<div class="footer">Prototype report · Forecasts are model outputs and should be interpreted with the supporting dashboard evidence. The selected Word document is a visual/content reference, not a substitute for verified runway evidence.</div>
</main></body></html>"""


def report_link(label: str = "See Report ↗", *, template_key: str = "overall", title: str | None = None, conversation=None, key: str = "report") -> None:
    """Render a browser link that opens the generated report in a new tab."""
    html = build_report_html(template_key=template_key, title=title, conversation=conversation)
    href = f"data:text/html;charset=utf-8,{quote(html)}"
    st.markdown(
        f'<a href="{href}" target="_blank" rel="noopener noreferrer" '
        f'style="display:inline-block;padding:.65rem 1rem;border:1px solid #0f172a;border-radius:8px;'
        f'color:#0f172a;text-decoration:none;font-weight:600;background:#fff">{escape(label)}</a>',
        unsafe_allow_html=True,
    )
