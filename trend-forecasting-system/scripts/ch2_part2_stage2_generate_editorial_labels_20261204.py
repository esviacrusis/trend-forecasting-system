"""Generate the Chapter 2 SS2025 editorial label file without DB writes."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_ss2025_editorial_labels_20261204.csv"
OUTPUT = ROOT / "files/ch2_part2_stage2_ss2025_editorial_labels_20261204.csv"
REPORT = ROOT / "files/ch2_part2_stage2_ss2025_editorial_labels_20261204.md"

POLICY = "editorial_complete_approved_article_universe_v2_20261204"
SCOPE = "3 verified SS2025 articles: Marie Claire; Harper's Bazaar Singapore; Who What Wear"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 80:
        raise ValueError(f"Expected 80 feature rows, found {len(rows)}")

    fields = list(rows[0].keys())
    additions = [
        "editorial_label_policy_version",
        "editorial_coverage_scope",
        "editorial_coverage_article_count",
        "editorial_label_decision",
    ]
    for field in additions:
        if field not in fields:
            fields.append(field)

    for row in rows:
        row["editorial_outcome_window_start"] = row.get("editorial_outcome_window_start") or "2025-01-01"
        row["editorial_outcome_window_end"] = row.get("editorial_outcome_window_end") or "2025-07-31"
        row["editorial_label_policy_version"] = POLICY
        row["editorial_coverage_scope"] = SCOPE
        row["editorial_coverage_article_count"] = "3"
        if row["editorial_label"] == "1":
            row["editorial_label_decision"] = "approved_editorial_presence"
        else:
            row["editorial_label"] = "0"
            row["editorial_label_source"] = SCOPE
            row["editorial_label_method"] = "complete_approved_article_review_color_absent"
            row["editorial_label_decision"] = "approved_editorial_absence"

    counts = Counter(row["editorial_label"] for row in rows)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    report = f"""# Chapter 2 — Part 2 — Stage 2 Output

## SS2025 Governed Editorial Labels

**Date:** 2026-12-04  
**Status:** COMPLETE — CSV output only  
**Database writes:** None  
**Model training:** None

## Result

| Measure | Rows |
|---|---:|
| Vogue feature rows | {len(rows)} |
| `editorial_label = 1` | {counts['1']} |
| `editorial_label = 0` | {counts['0']} |
| `editorial_label = NULL` | {counts['']} |
| Approved articles | 3 |
| Editorial outcome window | 2025-01-01 through 2025-07-31 |

## Policy applied

The three verified SS2025 articles are the complete approved editorial universe for this exercise. A color present in at least one approved article receives `1`; a color absent from all three receives `0`. The 16 valid editorial NBS colors that do not match the 80-row Vogue feature population remain audit-only and do not create feature rows.

## Output

`{OUTPUT.relative_to(ROOT)}`

The output preserves feature IDs, NBS identifiers, source lineage, mapping metadata, outcome windows, and the coverage policy version.

## Boundary confirmation

- No database rows were inserted or updated.
- `engineered_features` was not modified.
- No combined editorial/retail target was created.
- No model was trained.
- Retail labels remain separate.

## Next action

Proceed to **Chapter 2 → Part 2 → Stage 3 — Validate label timing, NBS linkage, and class balance**.
"""
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
