import csv
from collections import OrderedDict
from pathlib import Path


source_path = Path(
    "files/stage5output_editorial_ground_truth_nbs_mapping_accepted_20261130.csv"
)
output_path = Path(
    "files/stage6output_editorial_ground_truth_labels_ss2025_20261130.csv"
)

with source_path.open(newline="", encoding="utf-8") as source_file:
    source_rows = list(csv.DictReader(source_file))

groups = OrderedDict()
for row in source_rows:
    key = (row["iscc_nbs_number"], "SS", "2025")
    groups.setdefault(key, []).append(row)

output_rows = []
for (nbs_number, season, year), rows in groups.items():
    eligible = [
        row
        for row in rows
        if row["eligible_for_editorial_labeling"] == "yes"
    ]
    held = [row for row in rows if row not in eligible]
    urls = sorted({row["URL"] for row in rows if row["URL"]})
    terms = sorted({row["source_color_text"] for row in rows if row["source_color_text"]})
    publications = sorted({row["Magazine"] for row in rows if row["Magazine"]})
    statuses = sorted({row["nbs_mapping_status"] for row in rows})

    if eligible:
        label = "1"
        label_state = "positive_candidate"
        label_method = "confirmed eligible editorial evidence; provisional pending temporal policy"
        notes = "At least one Stage 4-eligible article supports this mapped NBS color."
    else:
        label = ""
        label_state = "unknown_held"
        label_method = "held due to evidence or cohort review status"
        notes = "No eligible evidence record; not assigned label 0."

    output_rows.append(
        {
            "iscc_nbs_number": nbs_number,
            "iscc_nbs_level1": rows[0]["iscc_nbs_level1"],
            "iscc_nbs_level2": rows[0]["iscc_nbs_level2"],
            "iscc_nbs_level3": rows[0]["iscc_nbs_level3"],
            "season": season,
            "year": year,
            "feature_link_key": f"{nbs_number}|{season}|{year}",
            "editorial_label": label,
            "label_state": label_state,
            "label_source": "editorial articles from revised SS2025 validation workbook",
            "label_method": label_method,
            "evidence_count_total": str(len(rows)),
            "eligible_evidence_count": str(len(eligible)),
            "held_evidence_count": str(len(held)),
            "unique_article_count": str(len(urls)),
            "source_color_terms": " | ".join(terms),
            "source_urls": " | ".join(urls),
            "publications": " | ".join(publications),
            "mapping_statuses": " | ".join(statuses),
            "nbs_mapping_acceptance": rows[0]["nbs_mapping_acceptance"],
            "notes": notes,
            "feature_id": "",
            "stage6_status": "editorial_label_candidate_assigned" if label else "editorial_label_held",
            "database_load_status": "not_ready",
        }
    )

output_fields = list(output_rows[0].keys())
with output_path.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"source_evidence_rows={len(source_rows)}")
print(f"aggregated_feature_grains={len(output_rows)}")
print(f"positive_candidates={sum(row['editorial_label'] == '1' for row in output_rows)}")
print(f"unknown_held={sum(row['label_state'] == 'unknown_held' for row in output_rows)}")
print(f"negative_labels={sum(row['editorial_label'] == '0' for row in output_rows)}")
print(f"output={output_path}")
