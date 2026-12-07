"""Stage 2: normalize SS2024 editorial article color observations."""

from __future__ import annotations

import csv
import hashlib
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage1output_ss2024_editorial_source_profile_20261202.csv"
OUTPUT = ROOT / "files/stage2output_ss2024_editorial_article_observations_20261202.csv"
REPORT = ROOT / "files/stage2output_ss2024_editorial_article_observations_20261202.md"


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"\s+", " ", value)
    return value.strip(" ,;\t\n").strip()


def split_terms(value: str) -> list[str]:
    terms = []
    for part in re.split(r"\s*,\s*", value or ""):
        part = part.strip()
        if part and part not in terms:
            terms.append(part)
    return terms


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = [row for row in csv.DictReader(handle) if row["scope_status"] == "eligible_ss2024_article"]
    if len(rows) != 6:
        raise ValueError(f"Expected 6 eligible SS2024 articles, found {len(rows)}.")

    observations = []
    for row in rows:
        for ordinal, raw_term in enumerate(split_terms(row["trending_colours_named"]), start=1):
            normalized = normalize_term(raw_term)
            observation_key = "|".join([row["article_url"], normalized])
            observation_id = hashlib.sha256(observation_key.encode("utf-8")).hexdigest()[:24]
            observations.append({
                "article_observation_id": observation_id,
                "source_row_number": row["source_row_number"],
                "season": "Spring",
                "year": "2024",
                "publication": row["publication"],
                "publication_date": row["publish_date"],
                "date_verified": row["date_verified"],
                "article_title": row["article_title"],
                "article_url": row["article_url"],
                "raw_color_term": raw_term,
                "normalized_color_term": normalized,
                "term_ordinal": ordinal,
                "outcome_window_start": "2024-01-01",
                "outcome_window_end": "2024-07-31",
                "source_file": row["source_file"],
            })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(observations[0]))
        writer.writeheader(); writer.writerows(observations)

    unique_terms = len({row["normalized_color_term"] for row in observations})
    duplicate_keys = len(observations) - len({row["article_observation_id"] for row in observations})
    report = f"""# Stage 2 SS2024 Editorial Article Observations

**Execution date:** 2026-12-02  
**Status:** Complete; normalized observation output only

## Results

| Measure | Result |
|---|---:|
| Eligible articles processed | {len(rows)} |
| Article/color observation rows | {len(observations)} |
| Unique normalized color terms | {unique_terms} |
| Duplicate observation keys | {duplicate_keys} |
| NBS mappings assigned | 0 |
| Editorial labels assigned | 0 |

## Method

- The source `Trending Colours Named` field was split on commas.
- Original terms were preserved in `raw_color_term`.
- Normalization lowercased terms, removed accents, normalized ampersands, and trimmed whitespace.
- Each observation retains article URL, publication, publication date, source row, and outcome window.
- Qualifiers inside a single term, such as parentheses or slash-separated wording, were preserved.

## Boundary confirmation

- This stage performs no NBS mapping.
- This stage does not infer editorial labels.
- No database changes were made.
- The three Stage 1 review rows remain excluded.

Next stage: Stage 3 — map normalized SS2024 editorial terms to the NBS standard.
"""
    REPORT.write_text(report, encoding="utf-8")
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY articles={len(rows)} observations={len(observations)} unique_terms={unique_terms} duplicates={duplicate_keys}")


if __name__ == "__main__":
    main()
