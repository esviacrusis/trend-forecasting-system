import csv
from collections import Counter
from pathlib import Path


source_path = Path(
    "files/stage4output_editorial_ground_truth_ss2025_evidence_review_20261130.csv"
)
output_path = Path(
    "files/stage5output_editorial_ground_truth_feature_linkage_20261130.csv"
)

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

output_rows = []
for source_row in source_rows:
    row = dict(source_row)
    nbs_number = source_row["iscc_nbs_number"]
    year = "2025"
    season = "SS"
    feature_link_key = f"{nbs_number}|{season}|{year}" if nbs_number else ""
    ready = source_row["evidence_review_status"] == "ready_for_manual_evaluator_review"

    row.update(
        {
            "feature_link_key": feature_link_key,
            "feature_id": "",
            "feature_link_status": "pending_engineered_features",
            "eligible_for_feature_linkage": "yes" if ready else "no",
            "feature_link_note": (
                "Candidate linkage key prepared; engineered_features.feature_id is not currently available."
                if ready
                else "Feature linkage held until evidence/cohort review is resolved."
            ),
            "load_eligibility": "no",
            "staging_stage": "stage_5",
            "staging_status": "ss2025_feature_linkage_prepared",
        }
    )
    output_rows.append(row)

output_fields = list(source_rows[0].keys()) + [
    "feature_link_key",
    "feature_id",
    "feature_link_status",
    "eligible_for_feature_linkage",
    "feature_link_note",
    "load_eligibility",
]

with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"source_rows={len(source_rows)}")
print(f"eligible_for_feature_linkage={sum(row['eligible_for_feature_linkage'] == 'yes' for row in output_rows)}")
print(f"held_for_evidence_review={sum(row['eligible_for_feature_linkage'] == 'no' for row in output_rows)}")
print(f"feature_ids_populated={sum(bool(row['feature_id']) for row in output_rows)}")
print(f"unique_feature_link_keys={len({row['feature_link_key'] for row in output_rows})}")
print(f"output={output_path}")
