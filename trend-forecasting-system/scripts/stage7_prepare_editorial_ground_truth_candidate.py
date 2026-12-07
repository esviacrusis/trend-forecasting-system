import csv
from pathlib import Path


source_path = Path(
    "files/stage6output_editorial_ground_truth_labels_ss2025_20261130.csv"
)
output_path = Path(
    "files/stage7output_editorial_ground_truth_candidate_ss2025_20261130.csv"
)

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

output_fields = [
    "feature_id",
    "feature_link_key",
    "iscc_nbs_number",
    "iscc_nbs_level1",
    "iscc_nbs_level2",
    "iscc_nbs_level3",
    "season",
    "year",
    "editorial_label",
    "label_state",
    "label_source",
    "label_method",
    "evidence_count_total",
    "eligible_evidence_count",
    "held_evidence_count",
    "unique_article_count",
    "source_color_terms",
    "source_urls",
    "publications",
    "mapping_statuses",
    "nbs_mapping_acceptance",
    "notes",
    "annotated_at_candidate",
    "candidate_status",
    "database_load_status",
]

output_rows = []
for source_row in source_rows:
    row = {field: source_row.get(field, "") for field in output_fields}
    row["feature_id"] = ""
    row["annotated_at_candidate"] = "2026-11-30"
    row["candidate_status"] = (
        "positive_candidate_pending_feature_link"
        if source_row["editorial_label"] == "1"
        else "held_unknown_pending_review"
    )
    row["database_load_status"] = "not_ready_feature_id_missing"
    output_rows.append(row)

with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"candidate_rows={len(output_rows)}")
print(f"positive_candidates={sum(row['editorial_label'] == '1' for row in output_rows)}")
print(f"held_unknown={sum(row['label_state'] == 'unknown_held' for row in output_rows)}")
print(f"feature_ids_populated={sum(bool(row['feature_id']) for row in output_rows)}")
print(f"output={output_path}")
