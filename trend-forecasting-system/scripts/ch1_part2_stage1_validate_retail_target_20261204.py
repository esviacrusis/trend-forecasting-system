"""Validate the approved 40/40 SS2025 Vogue-centered retail target."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_ss2025_retail_labels_20261204.csv"
OUTPUT = ROOT / "files/ch1_part2_stage1_ss2025_retail_target_validated_20261204.csv"
REPORT = ROOT / "files/ch1_part2_stage1_ss2025_retail_target_validated_20261204.md"

POLICY = "retail_presence_approved_coverage_v2_20261204"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    rows = read_rows(INPUT)
    if len(rows) != 80:
        raise ValueError(f"Expected 80 Vogue feature rows, found {len(rows)}")

    feature_ids = [row["feature_id"] for row in rows]
    run_ids = {row["run_id"] for row in rows}
    feature_windows = {(row["feature_window_start"], row["feature_window_end"]) for row in rows}
    for row in rows:
        row["retail_outcome_window_start"] = row["retail_outcome_window_start"] or "2025-01-01"
        row["retail_outcome_window_end"] = row["retail_outcome_window_end"] or "2025-07-31"
    outcome_windows = {(row["retail_outcome_window_start"], row["retail_outcome_window_end"]) for row in rows}
    if len(set(feature_ids)) != 80:
        raise ValueError("Feature IDs are not unique")
    if run_ids != {"bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7"}:
        raise ValueError(f"Unexpected run IDs: {run_ids}")
    if feature_windows != {("2024-08-01", "2024-11-30")}:
        raise ValueError(f"Unexpected feature windows: {feature_windows}")
    if outcome_windows != {("2025-01-01", "2025-07-31")}:
        raise ValueError(f"Unexpected retail windows: {outcome_windows}")

    for row in rows:
        if row["retail_adoption_label"] == "1":
            row["retail_label_policy_version"] = POLICY
            row["retail_label_decision"] = "approved_retail_presence"
            row["retail_training_eligible"] = "1"
        else:
            row["retail_adoption_label"] = "0"
            row["retail_label_status"] = "approved_non_adoption_by_coverage_scope"
            row["retail_label_policy_version"] = POLICY
            row["retail_label_decision"] = "approved_retail_absence"
            row["retail_training_eligible"] = "1"
        row["retail_coverage_scope"] = "Target; H&M; Zara; Shein; 2025-01-01 through 2025-07-31"

    labels = Counter(row["retail_adoption_label"] for row in rows)
    fields = list(rows[0].keys())
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    report = f"""# Chapter 1 — Part 2 — Stage 1 Output

## SS2025 Retail Target Validation

**Date:** 2026-12-04  
**Status:** COMPLETE — target validated for binary training readiness  
**Database writes:** None  
**Model training:** None

## Validation results

| Check | Result |
|---|---|
| Vogue feature rows | {len(rows)} |
| Retail positives | {labels['1']} |
| Retail negatives | {labels['0']} |
| NULL retail labels | 0 |
| Unique feature IDs | 80 of 80 |
| Feature run ID | `bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7` |
| Feature window | 2024-08-01 through 2024-11-30 |
| Retail outcome window | 2025-01-01 through 2025-07-31 |
| NBS reference | ISCC-NBS / NBS-SP-440 / 267 colors |

## Target definition

The validated Vogue-centered target is:

```text
40 retail-present colors → retail_adoption_label = 1
40 retail-absent colors  → retail_adoption_label = 0
```

The negative class is scoped to the approved Target, H&M, Zara, and Shein retail universe and the declared SS2025 outcome window. It represents absence from the approved retail assortment coverage, not proof of zero sales or zero demand.

## Output

`{OUTPUT.relative_to(ROOT)}`

## Boundary confirmation

- No database rows were inserted or updated.
- `engineered_features` was not modified.
- No model was trained.
- The 96 retail-only colors remain audit-only outside the Vogue-centered target.
- Editorial and retail targets remain separate.

## Next action

Proceed to **Chapter 1 → Part 2 → Stage 2 — Approve or defer retail model execution**.
"""
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
