"""Generate governed SS2025 retail labels without database writes."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_outcome_validation_dataset_20261202.csv"
OUTPUT = ROOT / "files/stage3output_ss2025_retail_labels_20261204.csv"
REPORT = ROOT / "files/stage3output_ss2025_retail_labels_20261204.md"

POLICY = "retail_complete_coverage_required_v1_20261204"
POSITIVE_METHOD = "validated_in_window_retail_presence"
NULL_METHOD = "coverage_incomplete_negative_not_authorized"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    rows = read_rows(INPUT)
    if len(rows) != 80:
        raise ValueError(f"Expected 80 frozen outcome rows, found {len(rows)}")

    fields = list(rows[0].keys())
    additions = [
        "retail_label_policy_version",
        "retail_coverage_scope",
        "retail_label_decision",
        "retail_training_eligible",
    ]
    for field in additions:
        if field not in fields:
            fields.append(field)

    positives = nulls = negatives = 0
    for row in rows:
        existing = (row.get("retail_adoption_label") or "").strip()
        row["retail_label_policy_version"] = POLICY
        row["retail_coverage_scope"] = "Approved retailers/product categories and 2025-01-01 through 2025-07-31 window"
        if existing == "1":
            row["retail_adoption_label"] = "1"
            row["retail_label_status"] = "provisional_positive_presence"
            row["retail_label_decision"] = POSITIVE_METHOD
            row["retail_training_eligible"] = "1"
            positives += 1
        elif existing == "0":
            raise ValueError("Unexpected existing retail negative label in source dataset")
        else:
            row["retail_adoption_label"] = ""
            row["retail_label_status"] = "coverage_incomplete_null"
            row["retail_label_decision"] = NULL_METHOD
            row["retail_training_eligible"] = "0"
            nulls += 1

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    report = (
        "# Stage 3 Output — SS2025 Governed Retail Labels\n\n"
        "**Chapter:** SS2025 Outcome-Based Model Completion and Validation  \n"
        "**Part:** Part 1 — Complete Retail Negative-Label Coverage  \n"
        "**Stage:** 3 — Generate governed retail labels  \n"
        "**Date:** 2026-12-04  \n"
        "**Status:** COMPLETE — CSV output only  \n"
        "**Database writes:** None  \n"
        "**Model training:** None\n\n"
        "## Result\n\n"
        f"| Measure | Rows |\n|---|---:|\n| Frozen feature rows | {len(rows)} |\n"
        f"| `retail_adoption_label = 1` | {positives} |\n"
        f"| `retail_adoption_label = 0` | {negatives} |\n"
        f"| `retail_adoption_label = NULL` | {nulls} |\n"
        "| Retail outcomes retained audit-only outside feature run | 96 |\n\n"
        "## Policy applied\n\n"
        "The 40 linked retail outcomes retain `retail_adoption_label = 1` as provisional in-window retail presence. The remaining feature rows remain NULL because complete retailer/product/category/date coverage was not demonstrated. No retail negative labels were created.\n\n"
        "## Training eligibility\n\n"
        "Only the 40 positive rows are marked as currently linked to the feature run. They are not sufficient for binary retail model training because the target contains no approved negative class.\n\n"
        "## Output\n\n"
        f"`{OUTPUT.relative_to(ROOT)}`\n\n"
        "## Boundary confirmation\n\n"
        "- No database rows were inserted or updated.\n"
        "- `engineered_features` was not modified.\n"
        "- No retail negative labels were fabricated.\n"
        "- The 96 unlinked outcomes were not converted to negatives.\n"
        "- No model was trained.\n"
    )
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
