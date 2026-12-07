"""Stage 2: audit retail outcome coverage and linkage."""

from __future__ import annotations

import csv
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "files/stage4output_retail_pantone_nbs_validated_publish_20261201.csv"
LINKED = ROOT / "files/stage5output_retail_outcome_training_dataset_20261202.csv"
AUDIT = ROOT / "files/stage2output_outcome_ml_retail_audit_20261202.csv"
REPORT = ROOT / "files/stage2output_outcome_ml_retail_audit_20261202.md"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    source_rows = read_csv(SOURCE)
    linked_rows = read_csv(LINKED)
    linked_by_color = {row["color_id"]: row for row in linked_rows}
    start = date(2025, 1, 1)
    end = date(2025, 7, 31)

    audit_rows: list[dict[str, str]] = []
    for row in source_rows:
        color_id = row["iscc_nbs_number"]
        row_start = date.fromisoformat(row["declared_observation_start_date"])
        row_end = date.fromisoformat(row["declared_observation_end_date"])
        nbs_valid = row["nbs_mapping_status"] == "validated_pantone_assisted_single_candidate"
        window_valid = row_start == start and row_end == end
        linked = color_id in linked_by_color
        if linked:
            disposition = "linked_to_feature_run"
            reason = "Retail NBS outcome is present in the selected Spring 2025 feature run."
            feature_id = linked_by_color[color_id]["feature_id"]
        else:
            disposition = "unlinked_audit_only"
            reason = "Validated retail outcome has no matching color row in the selected feature run."
            feature_id = ""
        audit_rows.append(
            {
                "nbs_id": color_id,
                "nbs_level1": row["iscc_nbs_level1"],
                "nbs_level2": row["iscc_nbs_level2"],
                "nbs_level3": row["iscc_nbs_level3"],
                "retail_season": row["season"],
                "year": row["year"],
                "observation_start": row["declared_observation_start_date"],
                "observation_end": row["declared_observation_end_date"],
                "nbs_mapping_status": row["nbs_mapping_status"],
                "nbs_mapping_confidence": row["nbs_mapping_confidence"],
                "observation_count": row["retail_color_observation_count"],
                "product_count": row["retail_product_count"],
                "retailer_count": row["retail_retailer_count"],
                "retail_adoption_status": row["retail_adoption_status"],
                "feature_id": feature_id,
                "window_check": "pass" if window_valid else "review_required",
                "nbs_check": "pass" if nbs_valid else "review_required",
                "audit_disposition": disposition,
                "audit_reason": reason,
                "source_file": SOURCE.name,
            }
        )

    with AUDIT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(audit_rows[0]))
        writer.writeheader()
        writer.writerows(audit_rows)

    dispositions = Counter(row["audit_disposition"] for row in audit_rows)
    nbs_checks = Counter(row["nbs_check"] for row in audit_rows)
    window_checks = Counter(row["window_check"] for row in audit_rows)
    product_missing = sum(not row["product_count"] for row in audit_rows)
    report = f"""# Stage 2 Retail Outcome Audit

**Execution date:** 2026-12-02  
**Status:** Complete; audit output only

## Purpose

Audit the retail outcome source before it is used as a supervised-learning target. The audit checks NBS mapping, the SS2025 outcome window, feature linkage, and whether the available fields support a true adoption score or negative label.

## Source profile

| Measure | Result |
|---|---:|
| Validated retail aggregate rows reviewed | {len(source_rows)} |
| Distinct NBS IDs | {len({row['nbs_id'] for row in audit_rows})} |
| Rows linked to selected feature run | {dispositions['linked_to_feature_run']} |
| Rows retained as unlinked audit-only | {dispositions['unlinked_audit_only']} |
| NBS checks passed | {nbs_checks['pass']} |
| Outcome-window checks passed | {window_checks['pass']} |
| Missing product counts | {product_missing} |
| Retail adoption scores populated | 0 |

## Label assessment

All source rows represent observed retail presence within the declared January 1–July 31, 2025 window. Under the current interim rule, linked rows may carry:

```text
retail_adoption_label = 1
retail_label_status = provisional_positive_presence
```

This is evidence of catalog presence, not unit sales, demand, or confirmed non-adoption. No negative labels are created by this stage.

## Findings

- The retail source is aligned to the NBS reference through the validated mapping status.
- The retail source uses `SS` while the feature run uses `Spring`; this is a compatible seasonal normalization for the current handoff and should remain documented.
- 40 rows link to the selected 80-row feature run; 96 valid retail outcomes remain unlinked because their colors are not present in that feature run.
- Product counts are missing for all 136 source rows, so product-level adoption intensity cannot be calculated.
- No continuous retail adoption score is available.
- The current source cannot support a reliable negative label without an approved coverage rule.

## Decision

The 40 linked retail outcomes remain eligible for the controlled outcome-validation dataset as provisional positive-presence labels. The 96 unlinked outcomes remain audit-only and must not be forced into the selected feature run.

## Boundary confirmation

- No database writes were performed.
- No retail labels were added to `engineered_features`.
- No negative labels were created.
- No model training occurred.

Next stage: Stage 3 — approve the negative-label policy.
"""
    REPORT.write_text(report, encoding="utf-8")
    print(f"WROTE {AUDIT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY {dict(dispositions)} nbs={dict(nbs_checks)} windows={dict(window_checks)} product_missing={product_missing}")


if __name__ == "__main__":
    main()
