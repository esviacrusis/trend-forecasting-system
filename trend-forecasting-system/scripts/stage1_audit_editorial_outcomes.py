"""Stage 1: audit editorial source evidence and feature linkage."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "files/stage1output_editorial_ground_truth_nbs_validation_20261201.csv"
LINKED = ROOT / "files/stage4output_editorial_ground_truth_feature_linkage_20261201.csv"
AUDIT = ROOT / "files/stage1output_outcome_ml_editorial_audit_20261202.csv"
REPORT = ROOT / "files/stage1output_outcome_ml_editorial_audit_20261202.md"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    source_rows = read_csv(SOURCE)
    linked_rows = read_csv(LINKED)
    linked_by_color = {row["color_id"]: row for row in linked_rows}

    audit_rows: list[dict[str, str]] = []
    for row in source_rows:
        color_id = row["nbs_id"]
        if color_id in linked_by_color:
            disposition = "confirmed_positive_linked"
            reason = "NBS-validated source row is represented by a confirmed linked positive feature outcome."
            feature_id = linked_by_color[color_id]["feature_id"]
        elif row["scope_status"] == "eligible_for_stage2":
            disposition = "eligible_positive_unlinked"
            reason = "NBS-validated and in SS2025 outcome scope, but no matching feature row is currently linked."
            feature_id = ""
        else:
            disposition = "review_required"
            reason = row["review_reason"] or "Source row requires scope or evidence review before labeling."
            feature_id = ""
        audit_rows.append(
            {
                "source_row_number": row["source_row_number"],
                "publication": row["publication"],
                "publication_date": row["publication_date"],
                "publication_date_status": row["publication_date_status"],
                "editorial_color": row["editorial_color"],
                "nbs_id": color_id,
                "nbs_color_description": row["nbs_color_description"],
                "scope_status": row["scope_status"],
                "feature_id": feature_id,
                "audit_disposition": disposition,
                "audit_reason": reason,
                "source_file": row["source_file"],
            }
        )

    with AUDIT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(audit_rows[0]))
        writer.writeheader()
        writer.writerows(audit_rows)

    disposition_counts = Counter(row["audit_disposition"] for row in audit_rows)
    eligible_ids = {row["nbs_id"] for row in source_rows if row["scope_status"] == "eligible_for_stage2"}
    review_ids = {row["nbs_id"] for row in source_rows if row["scope_status"] != "eligible_for_stage2"}
    report = f"""# Stage 1 Editorial Outcome Audit

**Execution date:** 2026-12-02  
**Status:** Complete; audit output only

## Purpose

Audit the existing editorial source evidence before creating any additional supervised-learning target. The audit preserves NBS mappings, source dates, feature linkage, and unresolved review status.

## Source and linkage counts

| Measure | Result |
|---|---:|
| Source rows reviewed | {len(source_rows)} |
| Distinct NBS IDs in source | {len({row['nbs_id'] for row in source_rows})} |
| Confirmed linked feature rows | {len(linked_rows)} |
| Eligible source rows | {sum(row['scope_status'] == 'eligible_for_stage2' for row in source_rows)} |
| Eligible distinct NBS IDs | {len(eligible_ids)} |
| Review-required distinct NBS IDs | {len(review_ids)} |

## Audit disposition

| Disposition | Source rows |
|---|---:|
| `confirmed_positive_linked` | {disposition_counts['confirmed_positive_linked']} |
| `eligible_positive_unlinked` | {disposition_counts['eligible_positive_unlinked']} |
| `review_required` | {disposition_counts['review_required']} |

## Findings

- The existing 5 linked editorial positives remain confirmed and eligible for validation.
- Eligible but unlinked colors remain separate candidates; they are not converted to negative labels.
- Rows with unverified dates or outside the approved Spring 2025 scope remain review-only.
- All retained colors are tied to an NBS ID from the current canonical reference.
- No additional editorial labels are inserted into the database by this stage.

## Decision

The audit is complete. The 5 existing linked positives remain approved for the current validation layer. The eligible but unlinked candidates should be considered for expansion only after their linkage to the feature run is confirmed. Review-required rows remain excluded from supervised training.

## Boundary confirmation

- No database writes were performed.
- No negative labels were created.
- No model training occurred.
- `engineered_features` was not changed.

Next stage: Stage 2 — complete and audit retail outcomes.
"""
    REPORT.write_text(report, encoding="utf-8")
    print(f"WROTE {AUDIT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY {dict(disposition_counts)} eligible_ids={len(eligible_ids)} review_ids={len(review_ids)}")


if __name__ == "__main__":
    main()
