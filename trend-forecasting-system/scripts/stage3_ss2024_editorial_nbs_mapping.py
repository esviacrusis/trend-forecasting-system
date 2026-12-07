"""Stage 3: map SS2024 editorial terms to NBS candidates."""

from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage2output_ss2024_editorial_article_observations_20261202.csv"
OUTPUT = ROOT / "files/stage3output_ss2024_editorial_nbs_mapping_20261202.csv"
REPORT = ROOT / "files/stage3output_ss2024_editorial_nbs_mapping_20261202.md"

sys.path.insert(0, str(ROOT))
from config import Config


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(char for char in value if not unicodedata.combining(char))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def load_canonical() -> tuple[dict[str, dict[str, str]], dict[str, list[dict[str, str]]]]:
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT color_id, iscc_nbs_number, canonical_name, iscc_nbs_level1,
                       iscc_nbs_level2, iscc_nbs_level3, synonyms,
                       nbs_reference_version, nbs_mapping_version
                FROM color_canonical
                WHERE status = 'active'
                ORDER BY color_id
                """
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    canonical = {}
    aliases = defaultdict(list)
    for color_id, nbs_number, name, level1, level2, level3, synonyms, ref_version, map_version in rows:
        item = {
            "color_id": str(color_id), "nbs_number": str(nbs_number), "canonical_name": name,
            "level1": level1, "level2": level2, "level3": level3,
            "reference_version": ref_version, "mapping_version": map_version,
        }
        canonical[str(color_id)] = item
        for alias in [name, level1, level2, level3] + list(synonyms or []):
            normalized = normalize_term(alias)
            if normalized and item not in aliases[normalized]:
                aliases[normalized].append(item)
    return canonical, aliases


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        source_rows = list(csv.DictReader(handle))
    canonical, aliases = load_canonical()
    if len(canonical) != 267:
        raise ValueError(f"Expected 267 active NBS rows, found {len(canonical)}.")

    output_rows = []
    statuses = Counter()
    for row in source_rows:
        term = normalize_term(row["normalized_color_term"])
        candidates = aliases.get(term, [])
        numbers = sorted({item["nbs_number"] for item in candidates}, key=int)
        ids = sorted({item["color_id"] for item in candidates}, key=int)
        names = sorted({item["canonical_name"] for item in candidates})
        if len(candidates) == 1:
            status = "mapped_exact_single_candidate"
            selected = candidates[0]
            confidence = "1.0"
        elif len(candidates) > 1:
            status = "ambiguous_multiple_nbs_candidates"
            selected = None
            confidence = ""
        else:
            status = "unmapped_no_exact_nbs_vocabulary_match"
            selected = None
            confidence = ""
        statuses[status] += 1
        output_rows.append({
            **row,
            "nbs_candidate_numbers": json.dumps(numbers),
            "nbs_candidate_color_ids": json.dumps(ids),
            "nbs_candidate_names": json.dumps(names, ensure_ascii=False),
            "nbs_number": selected["nbs_number"] if selected else "",
            "nbs_color_id": selected["color_id"] if selected else "",
            "nbs_level1": selected["level1"] if selected else "",
            "nbs_level2": selected["level2"] if selected else "",
            "nbs_level3": selected["level3"] if selected else "",
            "nbs_mapping_status": status,
            "nbs_mapping_confidence": confidence,
            "nbs_mapping_method": "exact_active_nbs_vocabulary",
            "nbs_reference_version": selected["reference_version"] if selected else "NBS-SP-440",
            "nbs_mapping_version": selected["mapping_version"] if selected else "nbs-only-reset-20261130",
        })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]))
        writer.writeheader(); writer.writerows(output_rows)
    examples = {}
    for status in statuses:
        examples[status] = [row["raw_color_term"] for row in output_rows if row["nbs_mapping_status"] == status][:12]
    REPORT.write_text(
        f"""# Stage 3 SS2024 Editorial NBS Mapping

**Execution date:** 2026-12-02  
**Status:** Complete; mapping output only  
**Canonical standard:** 267 active ISCC-NBS records

## Results

| Mapping status | Terms |
|---|---:|
| `mapped_exact_single_candidate` | {statuses['mapped_exact_single_candidate']} |
| `ambiguous_multiple_nbs_candidates` | {statuses['ambiguous_multiple_nbs_candidates']} |
| `unmapped_no_exact_nbs_vocabulary_match` | {statuses['unmapped_no_exact_nbs_vocabulary_match']} |
| **Total observations** | **{len(output_rows)}** |

## Example terms by status

```text
{json.dumps(examples, ensure_ascii=False, indent=2)}
```

## Method and limitations

- Exact matching used active NBS canonical names, hierarchy names, and stored canonical synonyms.
- Terms such as branded, descriptive, or fashion-specific names remain unmapped unless an exact approved NBS vocabulary match exists.
- Generic family terms may produce multiple NBS candidates and remain ambiguous.
- No Pantone inference or human evaluator override was applied.
- No editorial labels were assigned.
- No database changes were made.

The next stage should aggregate only approved mapped observations and retain ambiguous/unmapped terms for audit. A mapping review may be needed before declaring positives.

Next stage: Stage 4 — aggregate confirmed SS2024 editorial positive candidates.
""",
        encoding="utf-8",
    )
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY {dict(statuses)}")


if __name__ == "__main__":
    main()
