import csv
from collections import Counter
from pathlib import Path


source_path = Path(
    "files/stage3output_editorial_ground_truth_ss2025_terms_nbs_validated_20261130.csv"
)
output_path = Path(
    "files/stage4output_editorial_ground_truth_ss2025_evidence_review_20261130.csv"
)

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

output_rows = []
for source_row in source_rows:
    row = dict(source_row)
    source_verified = source_row["Date Verified"].strip().lower() == "yes"
    source_url_present = bool(source_row["URL"].strip())
    source_title = source_row["Article Title"].strip().lower()
    source_row_number = source_row["source_row_number"]

    if not source_verified:
        cohort_status = "review_required_unverified"
        cohort_note = "Source article date is unverified; do not use as confirmed outcome evidence."
    elif source_row_number in {"38", "40"} or "fall/winter" in source_title:
        cohort_status = "review_required_season_context"
        cohort_note = "Article title references Fall/Winter 2025; retain as supporting color evidence pending cohort decision."
    else:
        cohort_status = "eligible_for_ss2025_review"
        cohort_note = "Source article is verified and consistent with the SS2025 review cohort."

    validation_season = source_row.get("validation_season", "")
    if validation_season in {"Spring 2025", "Spring/Summer 2025"}:
        validation_scope = "ss2025_supporting_context"
    else:
        validation_scope = "supporting_term_only"

    nbs_number = source_row["iscc_nbs_number"].strip()
    nbs_valid = nbs_number.isdigit() and 1 <= int(nbs_number) <= 267

    if source_row["nbs_mapping_status"] == "mapped_exact":
        mapping_review = "exact_reference_match"
    else:
        mapping_review = "pending_4_evaluator_review"

    if not source_url_present:
        evidence_status = "review_required_missing_source_url"
    elif cohort_status != "eligible_for_ss2025_review":
        evidence_status = cohort_status
    elif not nbs_valid:
        evidence_status = "review_required_invalid_nbs_id"
    else:
        evidence_status = "ready_for_manual_evaluator_review"

    row.update(
        {
            "source_article_verified": "yes" if source_verified else "no",
            "source_url_present": "yes" if source_url_present else "no",
            "source_cohort_status": cohort_status,
            "source_cohort_note": cohort_note,
            "validation_evidence_scope": validation_scope,
            "nbs_id_valid_1_to_267": "yes" if nbs_valid else "no",
            "mapping_review_status": mapping_review,
            "evidence_review_status": evidence_status,
            "stage4_decision": "pending_manual_review",
            "stage4_notes": "Evidence review only; no editorial label assigned.",
            "staging_stage": "stage_4",
            "staging_status": "ss2025_editorial_evidence_review",
        }
    )
    output_rows.append(row)

output_fields = list(source_rows[0].keys()) + [
    "source_article_verified",
    "source_url_present",
    "source_cohort_status",
    "source_cohort_note",
    "validation_evidence_scope",
    "nbs_id_valid_1_to_267",
    "mapping_review_status",
    "evidence_review_status",
    "stage4_decision",
    "stage4_notes",
]

with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"source_rows={len(source_rows)}")
print(f"cohort_status={dict(Counter(row['source_cohort_status'] for row in output_rows))}")
print(f"evidence_review_status={dict(Counter(row['evidence_review_status'] for row in output_rows))}")
print(f"nbs_invalid_rows={sum(row['nbs_id_valid_1_to_267'] == 'no' for row in output_rows)}")
print(f"output={output_path}")
