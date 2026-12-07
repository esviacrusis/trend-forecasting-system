"""Stage 2: extract NBS vocabulary color terms from SS2024 post text."""

from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "files/stage0output_ss2024_social_extraction_source_manifest_20261202.csv"
OUTPUT = ROOT / "files/stage2output_ss2024_social_text_color_terms_20261202.csv"
REPORT = ROOT / "files/stage2output_ss2024_social_text_color_terms_20261202.md"
RUN_ID = "92f3694f-0159-462c-926f-088bd2e65a23"

import sys
sys.path.insert(0, str(ROOT))
from config import Config


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def main() -> None:
    with MANIFEST.open(newline="", encoding="utf-8-sig") as handle:
        manifest = list(csv.DictReader(handle))
    if len(manifest) != 16885:
        raise ValueError("The Stage 0 manifest must contain 16,885 posts.")

    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT post_id, text_content
                FROM social_posts
                WHERE created_at >= '2023-08-01'::timestamptz
                  AND created_at < '2023-12-01'::timestamptz
                ORDER BY created_at, post_id
                """
            )
            posts = dict(cur.fetchall())
            cur.execute(
                """
                SELECT color_id, iscc_nbs_number, canonical_name, iscc_nbs_level1,
                       iscc_nbs_level2, iscc_nbs_level3, synonyms
                FROM color_canonical
                WHERE status = 'active'
                ORDER BY color_id
                """
            )
            canonical_rows = cur.fetchall()
    finally:
        conn.close()

    alias_candidates: dict[str, list[dict[str, str]]] = defaultdict(list)
    for color_id, nbs_number, canonical_name, level1, level2, level3, synonyms in canonical_rows:
        candidates = [canonical_name, level1, level2, level3] + list(synonyms or [])
        candidate = {
            "color_id": str(color_id),
            "nbs_number": str(nbs_number),
            "canonical_name": canonical_name,
        }
        for alias in candidates:
            normalized = normalize_term(alias)
            if normalized and candidate not in alias_candidates[normalized]:
                alias_candidates[normalized].append(candidate)

    aliases = sorted(alias_candidates, key=lambda value: (-len(value), value))
    output_rows: list[dict[str, str]] = []
    posts_with_terms = set()
    term_counts = Counter()
    status_counts = Counter()

    for manifest_row in manifest:
        post_id = manifest_row["post_id"]
        text = posts.get(post_id) or ""
        normalized_text = normalize_term(text)
        matches = []
        occupied: list[tuple[int, int]] = []
        for alias in aliases:
            for match in re.finditer(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", normalized_text):
                span = match.span()
                if any(span[0] < end and start < span[1] for start, end in occupied):
                    continue
                occupied.append(span)
                matches.append((alias, match.group(0)))
        for alias, matched_text in sorted(matches, key=lambda item: item[0]):
            candidates = alias_candidates[alias]
            nbs_numbers = sorted({candidate["nbs_number"] for candidate in candidates}, key=int)
            candidate_ids = sorted({candidate["color_id"] for candidate in candidates}, key=int)
            candidate_names = sorted({candidate["canonical_name"] for candidate in candidates})
            status = "single_nbs_candidate" if len(nbs_numbers) == 1 else "ambiguous_nbs_candidate"
            output_rows.append(
                {
                    "post_id": post_id,
                    "extraction_run_id": RUN_ID,
                    "raw_color_term": matched_text,
                    "normalized_color_term": alias,
                    "nbs_candidate_numbers": json.dumps(nbs_numbers),
                    "nbs_candidate_color_ids": json.dumps(candidate_ids),
                    "nbs_candidate_names": json.dumps(candidate_names, ensure_ascii=False),
                    "term_mapping_status": status,
                    "evidence_type": "text",
                }
            )
            posts_with_terms.add(post_id)
            term_counts[alias] += 1
            status_counts[status] += 1

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        fieldnames = list(output_rows[0]) if output_rows else [
            "post_id", "extraction_run_id", "raw_color_term", "normalized_color_term",
            "nbs_candidate_numbers", "nbs_candidate_color_ids", "nbs_candidate_names",
            "term_mapping_status", "evidence_type",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    no_term_posts = len(manifest) - len(posts_with_terms)
    top_terms = term_counts.most_common(25)
    REPORT.write_text(
        f"""# Stage 2 SS2024 Social Text Color-Term Extraction

**Execution date:** 2026-12-02  
**Status:** Complete; text-extraction output only  
**Extraction run:** `{RUN_ID}`

## Method

Text was normalized for case, accents, punctuation, and whitespace. Terms were matched against active NBS canonical names, NBS hierarchy names, and stored canonical synonyms from `color_canonical`. The NBS vocabulary is used only for extraction and candidate identification; image extraction and final social-table ingestion are later stages.

## Results

| Measure | Result |
|---|---:|
| Source posts reviewed | {len(manifest)} |
| Posts with at least one NBS-vocabulary term | {len(posts_with_terms)} |
| Posts without an extracted NBS-vocabulary term | {no_term_posts} |
| Text term occurrences | {len(output_rows)} |
| Unique normalized terms | {len(term_counts)} |
| Single NBS candidate occurrences | {status_counts['single_nbs_candidate']} |
| Ambiguous NBS candidate occurrences | {status_counts['ambiguous_nbs_candidate']} |
| Active canonical rows used | {len(canonical_rows)} |

## Most frequent normalized terms

```text
{json.dumps(top_terms, ensure_ascii=False)}
```

## Interpretation

- A post without a matched NBS vocabulary term is not a negative color signal.
- Terms with multiple NBS candidates remain `ambiguous_nbs_candidate`.
- Source terms and candidate NBS IDs are preserved for later mapping review.
- No image colors were extracted in this stage.
- No rows were inserted into `social_post_extractions`.

Next stage: Stage 3 — image-color extraction.
""",
        encoding="utf-8",
    )
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY posts_with_terms={len(posts_with_terms)} term_rows={len(output_rows)} unique_terms={len(term_counts)} status={dict(status_counts)}")


if __name__ == "__main__":
    main()
