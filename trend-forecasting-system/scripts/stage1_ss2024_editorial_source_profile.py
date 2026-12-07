"""Stage 1: profile and scope the SS2024 editorial Numbers source."""

from __future__ import annotations

import csv
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/editorial_source_from_numbers_20261202.csv"
PROFILE = ROOT / "files/stage1output_ss2024_editorial_source_profile_20261202.csv"
REVIEW = ROOT / "files/stage1output_ss2024_editorial_date_scope_review_20261202.csv"
REPORT = ROOT / "files/stage1output_ss2024_editorial_source_profile_20261202.md"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        source_rows = list(csv.DictReader(handle))
    if len(source_rows) != 49:
        raise ValueError(f"Expected 49 rows from the Numbers export, found {len(source_rows)}.")

    profiled = []
    for index, row in enumerate(source_rows, start=2):
        year = row["Year"].strip()
        season = row["Season"].strip()
        publish = row["Publish Date"].strip()
        verified = row["Date Verified"].strip().lower()
        title = row["Article Title"].strip()
        title_lower = title.lower()
        status = "outside_ss2024_scope"
        reason = "Year/season is not Spring 2024."
        if year == "2024" and season.lower() == "spring":
            if verified != "yes" or not publish or publish == "unverified":
                status = "review_required"
                reason = "SS2024 candidate has an unverified or missing publication date."
            elif "fall 2024" in title_lower or "fall/winter 2024" in title_lower or "autumn 2024" in title_lower:
                status = "review_required"
                reason = "Article content refers to Fall/Winter 2024 rather than the SS2024 outcome scope."
            else:
                parsed = date.fromisoformat(publish)
                if date(2024, 1, 1) <= parsed <= date(2024, 7, 31):
                    status = "eligible_ss2024_article"
                    reason = "Verified Spring 2024 article published within the provisional outcome window."
                else:
                    status = "review_required"
                    reason = "Publication date falls outside the provisional SS2024 outcome window."
        profiled.append({
            "source_row_number": index,
            "year": year,
            "season": season,
            "publication": row["Magazine"],
            "publish_date": publish,
            "date_verified": row["Date Verified"],
            "trending_colours_named": row["Trending Colours Named"],
            "article_title": title,
            "article_url": row["URL"],
            "scope_status": status,
            "scope_reason": reason,
            "source_file": INPUT.name,
        })

    fields = list(profiled[0])
    with PROFILE.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(profiled)
    review_rows = [row for row in profiled if row["scope_status"] == "review_required"]
    with REVIEW.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(review_rows)

    counts = Counter(row["scope_status"] for row in profiled)
    ss2024 = [row for row in profiled if row["year"] == "2024" and row["season"].lower() == "spring"]
    report = f"""# Stage 1 SS2024 Editorial Source Profile

**Execution date:** 2026-12-02  
**Status:** Complete; source/date scope audit only  
**Source:** `Editorial_Trending_Colors_2023_2025_RetainedOneSheet.numbers`

## Source profile

| Measure | Result |
|---|---:|
| Exported source rows | {len(profiled)} |
| Source columns | 8 |
| 2024 Spring candidate rows | {len(ss2024)} |
| Eligible SS2024 article rows | {counts['eligible_ss2024_article']} |
| Review-required rows | {counts['review_required']} |
| Outside SS2024 scope | {counts['outside_ss2024_scope']} |
| Verified-date rows overall | {sum(row['date_verified'].lower() == 'yes' for row in profiled)} |

## Required source fields present

```text
Year
Season
Magazine
Publish Date
Date Verified
Trending Colours Named
Article Title
URL
```

## SS2024 scope decision

The workbook is useful for SS2024 editorial staging. Six rows are currently eligible based on Spring 2024 scope, verified dates, and article content. Three 2024 Spring candidates require review: two refer to Fall/Winter 2024 in the article title, and one has an unverified publication date.

Rows from 2024 Fall are not SS2024 outcome evidence even when they were published during 2024; they refer to a different seasonal scope or to SS2025 runway coverage.

## Limitations

- `Trending Colours Named` contains multiple editorial terms in a single cell.
- The terms are not NBS-standardized.
- Article dates and seasonal meaning require source-level review.
- The workbook contains no `feature_id`; linkage must happen after SS2024 engineered features are built.
- No labels were created and no database changes were made.

## Decision

Proceed to Stage 2 with the six eligible SS2024 article rows. Keep the three review-required 2024 Spring candidates separate until their date and seasonal relevance are approved.

Next stage: Stage 2 — extract and normalize SS2024 article color terms.
"""
    REPORT.write_text(report, encoding="utf-8")
    print(f"WROTE {PROFILE}")
    print(f"WROTE {REVIEW}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY {dict(counts)} ss2024_candidates={len(ss2024)}")


if __name__ == "__main__":
    main()
