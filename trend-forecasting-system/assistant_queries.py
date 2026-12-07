"""Read-only database queries used by the Home-page assistant.

The assistant intentionally keeps database access in this module so the
Streamlit interface does not contain SQL or connection-management logic.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

import pandas as pd

from db import DataProvider


REFERENCE_ROOT = Path(__file__).parent / "docs" / "reference"


def _read_reference_text(path: Path) -> str:
    """Read supported local reference formats without modifying the source file."""
    if path.suffix.lower() in {".md", ".txt"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml").decode("utf-8", errors="ignore")
        text = re.sub(r"</w:p>|</w:tc>", "\n", xml)
        text = re.sub(r"<[^>]+>", "", text)
        return re.sub(r"\s+", " ", text)
    return ""


def search_reference_documents(question: str, max_results: int = 3) -> list[dict[str, str]]:
    """Search approved Markdown and Word references for matching terms."""
    if not REFERENCE_ROOT.exists():
        return []

    terms = [
        term.lower()
        for term in re.findall(r"[a-zA-Z0-9][a-zA-Z0-9_-]{2,}", question)
        if term.lower() not in {"what", "how", "does", "the", "and", "for", "from"}
    ]
    if not terms:
        return []

    results: list[dict[str, str]] = []
    for path in sorted(REFERENCE_ROOT.rglob("*")):
        if path.suffix.lower() not in {".md", ".txt", ".docx"}:
            continue
        try:
            text = _read_reference_text(path)
        except (OSError, KeyError, zipfile.BadZipFile):
            continue
        normalized = text.lower()
        score = sum(normalized.count(term) for term in terms)
        if score == 0:
            continue
        first_term = next((term for term in terms if term in normalized), terms[0])
        position = normalized.find(first_term)
        start = max(0, position - 180)
        snippet = re.sub(r"\s+", " ", text[start : start + 480]).strip()
        results.append({"name": path.name, "snippet": snippet, "score": str(score)})

    results.sort(key=lambda item: (-int(item["score"]), item["name"]))
    return results[:max_results]


def get_top_trending_colors(limit: int = 10) -> pd.DataFrame:
    """Return colors ranked by total social-signal mentions."""
    query = """
        SELECT
            c.color_name,
            SUM(COALESCE(pcs.mention_count, 0)) AS total_mentions,
            ROUND(AVG(pcs.avg_sentiment)::numeric, 3) AS avg_sentiment
        FROM platform_color_signal AS pcs
        JOIN colors AS c
          ON c.color_id = pcs.color_id
        GROUP BY c.color_name
        HAVING SUM(COALESCE(pcs.mention_count, 0)) > 0
        ORDER BY total_mentions DESC, c.color_name
        LIMIT %s
    """
    provider = DataProvider()
    with provider.get_connection() as conn:
        return pd.read_sql_query(query, conn, params=(limit,))


def get_latest_forecasts(limit: int = 10) -> pd.DataFrame:
    """Return the most recent available model forecasts by color."""
    query = """
        SELECT
            c.color_name,
            mp.season,
            mp.year,
            mp.probability_high_impact,
            mp.predicted_label,
            mp.adoption_curve,
            mp.model_version,
            mp.run_id
        FROM model_predictions AS mp
        JOIN colors AS c
          ON c.color_id = mp.color_id
        WHERE mp.run_id = (
            SELECT run_id
            FROM model_predictions
            WHERE run_id IS NOT NULL
            ORDER BY created_at DESC
            LIMIT 1
        )
        ORDER BY mp.probability_high_impact DESC, c.color_name
        LIMIT %s
    """
    provider = DataProvider()
    with provider.get_connection() as conn:
        return pd.read_sql_query(query, conn, params=(limit,))


def get_social_signal_summary(color_name: str | None = None) -> pd.DataFrame:
    """Return social-signal totals, optionally filtered to a color."""
    query = """
        SELECT
            c.color_name,
            SUM(COALESCE(pcs.mention_count, 0)) AS total_mentions,
            ROUND(AVG(pcs.avg_sentiment)::numeric, 3) AS avg_sentiment,
            ROUND(AVG(pcs.velocity_score)::numeric, 3) AS avg_velocity,
            ROUND(AVG(pcs.persistence_score)::numeric, 3) AS avg_persistence
        FROM platform_color_signal AS pcs
        JOIN colors AS c
          ON c.color_id = pcs.color_id
        WHERE (%s IS NULL OR c.color_name ILIKE %s)
        GROUP BY c.color_name
        HAVING SUM(COALESCE(pcs.mention_count, 0)) > 0
        ORDER BY total_mentions DESC, c.color_name
        LIMIT 20
    """
    filter_value = f"%{color_name.strip()}%" if color_name else None
    provider = DataProvider()
    with provider.get_connection() as conn:
        return pd.read_sql_query(query, conn, params=(filter_value, filter_value))


def explain_forecast(color_name: str | None = None) -> pd.DataFrame:
    """Combine forecast and engineered-feature evidence for one color or all colors."""
    query = """
        SELECT
            c.color_name,
            mp.season,
            mp.year,
            mp.probability_high_impact,
            mp.predicted_label,
            mp.adoption_curve,
            ef.runway_looks_with_color,
            ef.runway_prominence_score,
            ef.editorial_mention_count,
            ef.twitter_weighted_engagement,
            ef.instagram_weighted_engagement,
            ef.cross_platform_coverage,
            ef.avg_velocity_score,
            ef.avg_persistence_score,
            ef.google_trends_avg_index,
            ef.google_trends_acceleration
        FROM model_predictions AS mp
        JOIN colors AS c
          ON c.color_id = mp.color_id
        LEFT JOIN engineered_features AS ef
          ON ef.color_id = mp.color_id
         AND ef.season = mp.season
         AND ef.year = mp.year
        WHERE mp.run_id = (
            SELECT run_id
            FROM model_predictions
            WHERE run_id IS NOT NULL
            ORDER BY created_at DESC
            LIMIT 1
        )
          AND (%s IS NULL OR c.color_name ILIKE %s)
        ORDER BY mp.probability_high_impact DESC, c.color_name
        LIMIT 20
    """
    filter_value = f"%{color_name.strip()}%" if color_name else None
    provider = DataProvider()
    with provider.get_connection() as conn:
        return pd.read_sql_query(query, conn, params=(filter_value, filter_value))
