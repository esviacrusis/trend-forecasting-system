import csv
from collections import Counter
from pathlib import Path


source_path = Path(
    "files/stage4output_editorial_ground_truth_ss2025_evidence_review_20261130.csv"
)
output_path = Path(
    "files/stage5output_editorial_ground_truth_nbs_mapping_accepted_20261130.csv"
)
mapping_authority = (
    "Additional Color Validation for SS2025_file generated Nov 30, 2026 (1).xlsx"
)

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

output_rows = []
for source_row in source_rows:
    if not source_row["iscc_nbs_number"].isdigit():
        raise ValueError(
            f"Missing NBS number for {source_row['normalized_color_term']}"
        )
    row = dict(source_row)
    row.update(
        {
            "nbs_mapping_acceptance": "accepted_supplied_mapping",
            "mapping_authority": mapping_authority,
            "mapping_authority_version": "NBS-SP-440",
            "mapping_evaluator_requirement": "not_required",
            "mapping_acceptance_note": (
                "Accepted from supplied 36-color validation reference; original validation status retained."
            ),
            "eligible_for_editorial_labeling": (
                "yes"
                if source_row["evidence_review_status"] == "ready_for_manual_evaluator_review"
                else "no"
            ),
            "editorial_label_status": "pending_stage_6",
            "staging_stage": "stage_5",
            "staging_status": "ss2025_nbs_mapping_accepted",
        }
    )
    output_rows.append(row)

output_fields = list(source_rows[0].keys()) + [
    "nbs_mapping_acceptance",
    "mapping_authority",
    "mapping_authority_version",
    "mapping_evaluator_requirement",
    "mapping_acceptance_note",
    "eligible_for_editorial_labeling",
    "editorial_label_status",
]

with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"accepted_rows={len(output_rows)}")
print(f"unique_terms={len({row['normalized_color_term'] for row in output_rows})}")
print(f"unique_nbs_ids={len({row['iscc_nbs_number'] for row in output_rows})}")
print(f"labeling_eligible={sum(row['eligible_for_editorial_labeling'] == 'yes' for row in output_rows)}")
print(f"labeling_held={sum(row['eligible_for_editorial_labeling'] == 'no' for row in output_rows)}")
print(f"mapping_status={dict(Counter(row['nbs_mapping_status'] for row in output_rows))}")
print(f"output={output_path}")
