"""Generate coverage-scoped SS2025 editorial labels without database writes."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_outcome_validation_dataset_20261202.csv"
POSITIVE_INPUT = ROOT / "files/stage5output_editorial_ground_truth_load_20261201.csv"
OUTPUT = ROOT / "files/stage3output_ss2025_editorial_labels_20261204.csv"
REPORT = ROOT / "files/stage3output_ss2025_editorial_labels_20261204.md"

POLICY = "editorial_complete_approved_source_set_v1_20261204"
SOURCE = "SS2025 approved editorial universe: 3 verified articles"
METHOD_POSITIVE = "complete_approved_article_review_color_present"
METHOD_NEGATIVE = "complete_approved_article_review_color_absent"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    rows = read_rows(INPUT)
    positive_rows = read_rows(POSITIVE_INPUT)
    positive_feature_ids = {row["feature_id"] for row in positive_rows}

    if len(rows) != 80:
        raise ValueError(f"Expected 80 frozen outcome rows, found {len(rows)}")
    if len(positive_feature_ids) != 5:
        raise ValueError(f"Expected 5 linked editorial positives, found {len(positive_feature_ids)}")

    output_fields = list(rows[0].keys())
    additions = [
        "editorial_label_policy_version",
        "editorial_coverage_scope",
        "editorial_coverage_article_count",
        "editorial_label_decision",
    ]
    for field in additions:
        if field not in output_fields:
            output_fields.append(field)

    positives = negatives = nulls = 0
    for row in rows:
        feature_id = row["feature_id"]
        if feature_id in positive_feature_ids:
            row["editorial_label"] = "1"
            row["editorial_label_source"] = "Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx"
            row["editorial_label_method"] = METHOD_POSITIVE
            row["editorial_label_decision"] = "approved_positive"
            positives += 1
        else:
            row["editorial_label"] = "0"
            row["editorial_label_source"] = SOURCE
            row["editorial_label_method"] = METHOD_NEGATIVE
            row["editorial_label_decision"] = "approved_negative_by_complete_source_set_absence"
            negatives += 1
        row["editorial_label_policy_version"] = POLICY
        row["editorial_coverage_scope"] = SOURCE
        row["editorial_coverage_article_count"] = "3"

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(rows)

    report = (
        "# Stage 3 Output — SS2025 Editorial Labels\n\n"
        "**Stage:** 3 — Governed editorial label generation  \n"
        "**Date:** 2026-12-04  \n"
        "**Status:** COMPLETE — CSV output only  \n"
        "**Database writes:** None  \n"
        "**Model training:** None\n\n"
        "## Result\n\n"
        f"| Measure | Rows |\n|---|---:|\n| Frozen feature rows | {len(rows)} |\n"
        f"| `editorial_label = 1` | {positives} |\n"
        f"| `editorial_label = 0` | {negatives} |\n"
        f"| `editorial_label = NULL` | {nulls} |\n"
        "| Approved editorial articles | 3 |\n\n"
        "## Policy applied\n\n"
        "The three verified SS2025 articles were treated as the complete approved editorial universe for this exercise. A color present in at least one approved article received `1`; a color absent from all three received `0`. No global editorial-media completeness claim is made.\n\n"
        "## Output\n\n"
        f"`{OUTPUT.relative_to(ROOT)}`\n\n"
        "The file preserves the frozen feature run, NBS linkage, outcome windows, and source lineage. It adds the policy version, coverage scope, article count, and label decision.\n\n"
        "## Boundary confirmation\n\n"
        "- No database rows were inserted or updated.\n"
        "- `engineered_features` was not modified.\n"
        "- The proxy model was not rerun.\n"
        "- No supervised model was trained.\n"
        "- Editorial and retail targets remain separate.\n"
    )
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
