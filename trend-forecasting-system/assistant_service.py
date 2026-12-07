"""Question routing and response formatting for the Home-page assistant."""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

from assistant_queries import (
    explain_forecast,
    get_latest_forecasts,
    get_social_signal_summary,
    get_top_trending_colors,
    search_reference_documents,
)


@dataclass(frozen=True)
class ReportIntent:
    """The report type inferred from a user's natural-language request."""

    template_key: str
    label: str
    title: str


def detect_report_intent(question: str) -> ReportIntent | None:
    """Detect one of the three SS27 report intents without exact wording matching."""
    normalized = re.sub(r"[^a-z0-9]+", " ", question.lower()).strip()
    if not normalized:
        return None

    report_terms = (
        "trend", "trends", "forecast", "outlook", "fashion", "wear", "report", "brief",
        "direction", "style", "look", "looks", "what will", "what is",
    )
    season_terms = (
        "2027", "27", "spring summer", "spring and summer", "spring summer 2027",
        "ss27", "ss 27", "next year",
    )
    if not any(term in normalized for term in report_terms):
        return None
    if not any(term in normalized for term in season_terms):
        return None

    has_mens = bool(re.search(r"\bmenswear\b|\bmen\b|\bmale\b|\bgentleman\b|\bgentlemen\b", normalized))
    has_womens = bool(re.search(r"\bwomenswear\b|\bwomen\b|\bfemale\b|\bladies\b|\bwoman\b", normalized))

    if has_mens and not has_womens:
        return ReportIntent("menswear", "Men’s trends for 2027", "SS27 Menswear Trend Report")
    if has_womens and not has_mens:
        return ReportIntent("womenswear", "Women’s trends for 2027", "SS27 Womenswear Trend Report")
    return ReportIntent("overall", "Overall Spring/Summer 2027 trends", "SS27 Fashion Trends Report")


def report_preview(intent: ReportIntent) -> str:
    """Return a concise confirmation message before HTML generation."""
    return (
        f"I interpreted your request as **{intent.label}**.\n\n"
        f"I’ll use the **{intent.template_key}** Word reference and prepare a report preview. "
        "Review the scope below, then choose **Generate HTML report** to open it in a new tab."
    )


def _format_number(value, decimals: int = 3) -> str:
    if pd.isna(value):
        return "not available"
    if isinstance(value, float):
        return f"{value:.{decimals}f}"
    return f"{value:,}"


def _extract_color(question: str) -> str | None:
    match = re.search(r"(?:for|about|on)\s+([a-z][a-z -]{2,30})", question.lower())
    if not match:
        return None
    value = match.group(1).strip(" ?.!,")
    stop_words = {"the", "this", "that", "these", "those"}
    return None if value in stop_words else value


def _format_trending_colors(df: pd.DataFrame) -> str:
    if df.empty:
        return "I could not find social-signal trend records in the database."
    lines = ["Here are the leading colors by recorded social-signal mentions:"]
    for index, row in enumerate(df.itertuples(index=False), start=1):
        sentiment = _format_number(row.avg_sentiment)
        lines.append(
            f"{index}. **{row.color_name}** — {int(row.total_mentions):,} mentions; "
            f"average sentiment: {sentiment}."
        )
    return "\n".join(lines)


def _format_forecasts(df: pd.DataFrame) -> str:
    if df.empty:
        return "I could not find model forecast records in the database."
    lines = ["Here are the latest available model forecasts:"]
    for row in df.itertuples(index=False):
        probability = float(row.probability_high_impact) * 100
        label = "high impact" if bool(row.predicted_label) else "not high impact"
        lines.append(
            f"- **{row.color_name}** ({row.season} {row.year}) — "
            f"{probability:.1f}% high-impact probability, {label}, "
            f"adoption curve: {row.adoption_curve}."
        )
    return "\n".join(lines)


def _format_social_signals(df: pd.DataFrame) -> str:
    if df.empty:
        return "I could not find matching social-signal records."
    lines = ["Social-signal summary:"]
    for row in df.itertuples(index=False):
        lines.append(
            f"- **{row.color_name}** — {int(row.total_mentions):,} mentions; "
            f"sentiment {_format_number(row.avg_sentiment)}; "
            f"velocity {_format_number(row.avg_velocity)}; "
            f"persistence {_format_number(row.avg_persistence)}."
        )
    return "\n".join(lines)


def _format_explanation(df: pd.DataFrame) -> str:
    if df.empty:
        return "I could not find forecast evidence for that color."
    row = df.iloc[0]
    probability = float(row["probability_high_impact"]) * 100
    evidence = [
        f"The latest forecast for **{row['color_name']}** ({row['season']} {row['year']}) "
        f"is {probability:.1f}% high-impact probability with an "
        f"{row['adoption_curve']} adoption curve.",
    ]
    metrics = [
        ("runway looks", row["runway_looks_with_color"]),
        ("runway prominence", row["runway_prominence_score"]),
        ("editorial mentions", row["editorial_mention_count"]),
        ("Twitter engagement", row["twitter_weighted_engagement"]),
        ("Instagram engagement", row["instagram_weighted_engagement"]),
        ("cross-platform coverage", row["cross_platform_coverage"]),
        ("Google Trends average index", row["google_trends_avg_index"]),
    ]
    available = [f"{label}: {_format_number(value)}" for label, value in metrics if not pd.isna(value)]
    if available:
        evidence.append("Available supporting features: " + "; ".join(available) + ".")
    evidence.append(
        "This is an evidence summary, not a causal explanation; the model prediction should be interpreted together with the dashboard data."
    )
    return "\n\n".join(evidence)


def _format_reference_results(results: list[dict[str, str]]) -> str:
    if not results:
        return "I could not find a matching passage in the approved local reference documents."
    lines = ["I found these relevant project-reference passages:"]
    for result in results:
        lines.append(f"- **{result['name']}** — {result['snippet']}")
    return "\n".join(lines)


def answer_user_question(question: str) -> str:
    """Route a user question to a read-only project-data response."""
    normalized = question.strip().lower()
    if not normalized:
        return "Please enter a question about trends, forecasts, colors, or social signals."

    report_intent = detect_report_intent(question)
    if report_intent is not None:
        return report_preview(report_intent)

    color = _extract_color(question)
    try:
        if any(term in normalized for term in (
            "documentation",
            "methodology",
            "reference",
            "cielab",
            "database table",
            "how does the system",
            "how is the system",
        )):
            return _format_reference_results(search_reference_documents(question))
        if any(term in normalized for term in ("explain", "why", "support", "evidence")) and "forecast" in normalized:
            return _format_explanation(explain_forecast(color))
        if any(term in normalized for term in ("forecast", "predict", "prediction", "adoption")):
            return _format_forecasts(get_latest_forecasts())
        if any(term in normalized for term in ("social", "mention", "sentiment", "engagement", "signal")):
            return _format_social_signals(get_social_signal_summary(color))
        if any(term in normalized for term in ("trend", "trending", "top color", "popular color")):
            return _format_trending_colors(get_top_trending_colors())
    except Exception:
        return (
            "I could not retrieve that project data right now. Please verify the database connection "
            "and try again."
        )

    return (
        "I can answer questions about trending colors, model forecasts, social signals, and forecast evidence. "
        "Try asking, ‘What colors are trending?’ or ‘Explain the latest forecast.’"
    )
