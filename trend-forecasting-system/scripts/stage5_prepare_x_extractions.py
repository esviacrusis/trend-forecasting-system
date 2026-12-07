import csv
import json
from collections import OrderedDict

source_path = "files/stage4output_x_extractions_nbs_mapped_20261130.csv"
output_path = "files/stage5output_x_social_post_extractions_load_ready_20261130.csv"

def pg_array(values):
    cleaned = []
    for value in values:
        if value is None or value == "":
            continue
        text = str(value).replace("\\", "\\\\").replace('"', '\\"')
        cleaned.append(f'"{text}"')
    return "{" + ",".join(cleaned) + "}"

with open(source_path, newline="") as source_file:
    rows = list(csv.DictReader(source_file))

groups = OrderedDict()
for row in rows:
    key = (row["post_id"].strip(), row["run_id"].strip())
    groups.setdefault(key, []).append(row)

output_fields = [
    "post_id", "extracted_at", "detected_color_terms", "detected_color_ids",
    "sentiment_score", "fashion_context_score", "dominant_colors_lab",
    "color_proportion", "original_color_terms", "normalized_color_terms",
    "iscc_nbs_numbers", "iscc_nbs_level1", "iscc_nbs_level2", "iscc_nbs_level3",
    "color_mapping_statuses", "color_mapping_confidences", "evidence_types",
    "nbs_mapping_version", "nbs_reference_version", "run_id",
    "source_run_label", "source_observation_count", "source_image_count",
    "post_mapping_status", "load_status", "load_note",
]

output_rows = []
for (post_id, source_run_label), post_rows in groups.items():
    by_nbs = OrderedDict()
    for row in post_rows:
        by_nbs.setdefault(row["iscc_nbs_number"], row)
    mapping_rows = list(by_nbs.values())

    lab_observations = []
    proportion_observations = []
    for row in post_rows:
        lab_observations.append({
            "image_key": row["image_key"],
            "media_index": row["media_index"],
            "color_rank": row["color_rank"],
            "nbs_number": int(row["iscc_nbs_number"]),
            "canonical_name": row["iscc_nbs_level3"],
            "centroid_l": row["centroid_l"],
            "centroid_a": row["centroid_a"],
            "centroid_b": row["centroid_b"],
            "prominence_score": row["prominence_score"],
            "delta_e": row["delta_e"],
        })
        proportion_observations.append({
            "image_key": row["image_key"],
            "media_index": row["media_index"],
            "color_rank": row["color_rank"],
            "nbs_number": int(row["iscc_nbs_number"]),
            "proportion": row["proportion"],
            "prominence_score": row["prominence_score"],
        })

    output_rows.append({
        "post_id": post_id,
        "extracted_at": "2026-11-23T00:00:00+00:00",
        "detected_color_terms": pg_array(row["source_color_id"] for row in mapping_rows),
        "detected_color_ids": pg_array(row["iscc_nbs_number"] for row in mapping_rows),
        "sentiment_score": "",
        "fashion_context_score": "",
        "dominant_colors_lab": json.dumps(lab_observations, separators=(",", ":")),
        "color_proportion": json.dumps(proportion_observations, separators=(",", ":")),
        "original_color_terms": pg_array(row["measured_shade_name"] for row in mapping_rows),
        "normalized_color_terms": pg_array(row["iscc_nbs_level3"] for row in mapping_rows),
        "iscc_nbs_numbers": pg_array(row["iscc_nbs_number"] for row in mapping_rows),
        "iscc_nbs_level1": pg_array(row["iscc_nbs_level1"] for row in mapping_rows),
        "iscc_nbs_level2": pg_array(row["iscc_nbs_level2"] for row in mapping_rows),
        "iscc_nbs_level3": pg_array(row["iscc_nbs_level3"] for row in mapping_rows),
        "color_mapping_statuses": pg_array(row["nbs_mapping_status"] for row in mapping_rows),
        "color_mapping_confidences": pg_array(row["nbs_mapping_confidence"] for row in mapping_rows),
        "evidence_types": pg_array("image" for _ in mapping_rows),
        "nbs_mapping_version": "nbs-only-reset-20261130",
        "nbs_reference_version": "NBS-SP-440",
        "run_id": "",
        "source_run_label": source_run_label,
        "source_observation_count": len(post_rows),
        "source_image_count": len({row["image_key"] for row in post_rows}),
        "post_mapping_status": "matched_current_social_posts",
        "load_status": "pending_database_run_id",
        "load_note": "Create a new database runs.run_id for the X/Twitter ingestion before loading.",
    })

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"source_rows={len(rows)} output_rows={len(output_rows)} source_images={len({r['image_key'] for r in rows})} output={output_path}")
