import csv
import json
from collections import OrderedDict

source_path = "files/stage4output_instagram_extractions_nbs_mapped_20261130.csv"
output_path = "files/stage5output_instagram_social_post_extractions_load_ready_20261130.csv"

def pg_array(values):
    cleaned = []
    for value in values:
        if value is None or value == "":
            continue
        text = str(value).replace("\\", "\\\\").replace('"', '\\"')
        cleaned.append(f'"{text}"')
    return "{" + ",".join(cleaned) + "}"

def unique(values):
    seen = set()
    result = []
    for value in values:
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return result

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
        nbs = row["iscc_nbs_number"]
        by_nbs.setdefault(nbs, row)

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

    first = post_rows[0]
    pending_parent = any(row["post_mapping_status"] == "pending_official_social_posts" for row in post_rows)
    mapping_rows = list(by_nbs.values())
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
        "post_mapping_status": "pending_official_social_posts" if pending_parent else "matched_current_social_posts",
        "load_status": "blocked_parent_social_posts" if pending_parent else "pending_database_run_id",
        "load_note": "Create/map a database runs.run_id before loading; official social_posts parent is still pending." if pending_parent else "Create/map a database runs.run_id before loading; post_id currently resolves in social_posts.",
    })

with open(output_path, "w", newline="") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(output_rows)

pending = sum(row["post_mapping_status"] == "pending_official_social_posts" for row in output_rows)
print(f"source_rows={len(rows)} output_rows={len(output_rows)} pending_parent_rows={pending} output={output_path}")
