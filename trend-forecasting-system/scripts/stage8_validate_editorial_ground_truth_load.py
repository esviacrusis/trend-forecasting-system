import csv
from pathlib import Path


source_path = Path(
    "files/stage7output_editorial_ground_truth_candidate_ss2025_20261130.csv"
)
projection_path = Path(
    "files/stage8output_editorial_ground_truth_load_projection_20261130.csv"
)
report_path = Path(
    "files/stage8output_editorial_ground_truth_load_validation_20261130.md"
)

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

positive_rows = [row for row in source_rows if row["editorial_label"] in {"0", "1"}]
held_rows = [row for row in source_rows if row["editorial_label"] == ""]

checks = {
    "candidate_rows_present": len(source_rows) == 29,
    "positive_label_rows": len(positive_rows) == 21,
    "held_rows_excluded": len(held_rows) == 8,
    "labels_valid_0_or_1": all(row["editorial_label"] in {"0", "1"} for row in positive_rows),
    "feature_ids_present": all(bool(row["feature_id"]) for row in positive_rows),
    "feature_link_keys_unique": len({row["feature_link_key"] for row in positive_rows}) == len(positive_rows),
    "nbs_ids_valid": all(row["iscc_nbs_number"].isdigit() and 1 <= int(row["iscc_nbs_number"]) <= 267 for row in positive_rows),
    "positive_evidence_present": all(int(row["eligible_evidence_count"]) > 0 for row in positive_rows),
    "source_lineage_present": all(bool(row["source_urls"]) for row in positive_rows),
}

load_ready = all(checks.values())

projection_fields = [
    "feature_id",
    "editorial_label",
    "label_source",
    "label_method",
    "notes",
    "annotated_at",
    "feature_link_key",
    "iscc_nbs_number",
    "season",
    "year",
    "evidence_count_total",
    "eligible_evidence_count",
    "unique_article_count",
    "source_color_terms",
    "source_urls",
    "publications",
    "mapping_statuses",
    "load_status",
]

projection_rows = []
for row in positive_rows:
    projection_rows.append(
        {
            "feature_id": row["feature_id"],
            "editorial_label": row["editorial_label"],
            "label_source": row["label_source"],
            "label_method": row["label_method"],
            "notes": row["notes"],
            "annotated_at": "2026-11-30",
            "feature_link_key": row["feature_link_key"],
            "iscc_nbs_number": row["iscc_nbs_number"],
            "season": row["season"],
            "year": row["year"],
            "evidence_count_total": row["evidence_count_total"],
            "eligible_evidence_count": row["eligible_evidence_count"],
            "unique_article_count": row["unique_article_count"],
            "source_color_terms": row["source_color_terms"],
            "source_urls": row["source_urls"],
            "publications": row["publications"],
            "mapping_statuses": row["mapping_statuses"],
            "load_status": "blocked_missing_feature_id" if not load_ready else "ready_for_ingestion",
        }
    )

with projection_path.open("w", newline="", encoding="utf-8") as projection_file:
    writer = csv.DictWriter(projection_file, fieldnames=projection_fields)
    writer.writeheader()
    writer.writerows(projection_rows)

with report_path.open("w", encoding="utf-8") as report_file:
    report_file.write("# Stage 8 Editorial Ground Truth Load Validation\n\n")
    report_file.write("    stage: 8\n")
    report_file.write(f"    status: {'ready_for_ingestion' if load_ready else 'blocked'}\n")
    report_file.write("    database_written: no\n\n")
    report_file.write("## Validation checks\n\n")
    for name, passed in checks.items():
        report_file.write(f"- {'PASS' if passed else 'FAIL'} — {name}\n")
    report_file.write("\n## Results\n\n")
    report_file.write(f"- Candidate rows: {len(source_rows)}\n")
    report_file.write(f"- Positive load candidates: {len(positive_rows)}\n")
    report_file.write(f"- Held rows excluded: {len(held_rows)}\n")
    report_file.write(f"- Feature IDs populated: {sum(bool(row['feature_id']) for row in positive_rows)}\n")
    report_file.write("- Database ingestion: not performed\n\n")
    report_file.write("## Blocking condition\n\n")
    report_file.write("The final projection cannot be ingested until each positive candidate is linked to an existing `engineered_features.feature_id`.\n")

print(f"candidate_rows={len(source_rows)}")
print(f"positive_load_candidates={len(positive_rows)}")
print(f"held_rows_excluded={len(held_rows)}")
print(f"feature_ids_populated={sum(bool(row['feature_id']) for row in positive_rows)}")
print(f"load_ready={load_ready}")
print(f"projection={projection_path}")
print(f"report={report_path}")
