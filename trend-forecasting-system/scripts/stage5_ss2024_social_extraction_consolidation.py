"""Stage 5: consolidate SS2024 social observations by post."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage4output_ss2024_social_extractions_nbs_mapped_20261202.csv"
MANIFEST = ROOT / "files/stage0output_ss2024_social_extraction_source_manifest_20261202.csv"
OUTPUT = ROOT / "files/stage5output_ss2024_social_post_extractions_20261202.csv"
REPORT = ROOT / "files/stage5output_ss2024_social_post_extractions_20261202.md"
RUN_ID = "92f3694f-0159-462c-926f-088bd2e65a23"


def append_unique(values: list[str], value: str) -> None:
    if value and value not in values:
        values.append(value)


def main() -> None:
    with MANIFEST.open(newline="", encoding="utf-8-sig") as handle:
        manifest = list(csv.DictReader(handle))
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        observations = list(csv.DictReader(handle))
    if len(manifest) != 16885:
        raise ValueError("Expected the frozen 16,885-post manifest.")

    grouped: dict[str, dict[str, object]] = defaultdict(lambda: {
        "detected_color_terms": [], "detected_color_ids": [], "original_color_terms": [],
        "normalized_color_terms": [], "iscc_nbs_numbers": [], "iscc_nbs_level1": [],
        "iscc_nbs_level2": [], "iscc_nbs_level3": [], "mapping_statuses": [],
        "mapping_confidences": [], "evidence_types": [], "dominant_colors_lab": [],
        "color_proportion": [], "unresolved": [], "media_urls": [], "statuses": [],
    })
    for row in observations:
        group = grouped[row["post_id"]]
        status = row["nbs_mapping_status"]
        append_unique(group["mapping_statuses"], status)
        append_unique(group["evidence_types"], row["evidence_type"])
        append_unique(group["mapping_confidences"], row["nbs_mapping_confidence"])
        append_unique(group["statuses"], status)
        if row["evidence_type"] == "text":
            append_unique(group["detected_color_terms"], row["raw_color_term"])
            append_unique(group["original_color_terms"], row["raw_color_term"])
            append_unique(group["normalized_color_terms"], row["normalized_color_term"])
        else:
            if row["media_url"]:
                append_unique(group["media_urls"], row["media_url"])
            if row["nbs_level3"]:
                append_unique(group["detected_color_terms"], row["nbs_level3"])
                append_unique(group["normalized_color_terms"], row["nbs_level3"])
            if row["lab_l"]:
                group["dominant_colors_lab"].append({
                    "rank": row["color_rank"], "l": row["lab_l"], "a": row["lab_a"], "b": row["lab_b"],
                    "nbs_number": row["nbs_number"], "distance": row["nbs_distance_lab"],
                })
            if row["proportion"]:
                group["color_proportion"].append({"rank": row["color_rank"], "proportion": row["proportion"]})
        for key, group_key in [("nbs_color_id", "detected_color_ids"), ("nbs_number", "iscc_nbs_numbers"),
                               ("nbs_level1", "iscc_nbs_level1"), ("nbs_level2", "iscc_nbs_level2"),
                               ("nbs_level3", "iscc_nbs_level3")]:
            append_unique(group[group_key], row[key])
        if status in {"ambiguous", "image_processing_failed"}:
            group["unresolved"].append({
                "evidence_type": row["evidence_type"],
                "raw_color_term": row["raw_color_term"],
                "candidate_numbers": row["nbs_candidate_numbers"],
                "status": status,
                "media_url": row["media_url"],
            })

    output_rows = []
    for post_id, group in sorted(grouped.items()):
        output_rows.append({
            "post_id": post_id,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "detected_color_terms": json.dumps(group["detected_color_terms"], ensure_ascii=False),
            "detected_color_ids": json.dumps(group["detected_color_ids"]),
            "sentiment_score": "",
            "fashion_context_score": "",
            "dominant_colors_lab": json.dumps(group["dominant_colors_lab"], ensure_ascii=False),
            "color_proportion": json.dumps(group["color_proportion"], ensure_ascii=False),
            "original_color_terms": json.dumps(group["original_color_terms"], ensure_ascii=False),
            "normalized_color_terms": json.dumps(group["normalized_color_terms"], ensure_ascii=False),
            "iscc_nbs_numbers": json.dumps(group["iscc_nbs_numbers"]),
            "iscc_nbs_level1": json.dumps(group["iscc_nbs_level1"], ensure_ascii=False),
            "iscc_nbs_level2": json.dumps(group["iscc_nbs_level2"], ensure_ascii=False),
            "iscc_nbs_level3": json.dumps(group["iscc_nbs_level3"], ensure_ascii=False),
            "color_mapping_statuses": json.dumps(group["mapping_statuses"]),
            "color_mapping_confidences": json.dumps(group["mapping_confidences"]),
            "evidence_types": json.dumps(group["evidence_types"]),
            "nbs_mapping_version": "nbs-only-reset-20261130",
            "nbs_reference_version": "NBS-SP-440",
            "run_id": RUN_ID,
            "source_observation_count": sum(1 for row in observations if row["post_id"] == post_id),
            "unresolved_observation_count": len(group["unresolved"]),
            "unresolved_observations_json": json.dumps(group["unresolved"], ensure_ascii=False),
            "consolidation_status": "ready_for_schema_validation",
        })

    fields = list(output_rows[0].keys()) if output_rows else []
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    source_ids = {row["post_id"] for row in manifest}
    text_ids = {row["post_id"] for row in observations if row["evidence_type"] == "text"}
    image_ids = {row["post_id"] for row in observations if row["evidence_type"] == "image" and row["nbs_mapping_status"] != "image_processing_failed"}
    unresolved_posts = sum(int(row["unresolved_observation_count"]) > 0 for row in output_rows)
    REPORT.write_text(
        f"""# Stage 5 SS2024 Social Extraction Consolidation

**Execution date:** 2026-12-02  
**Status:** Complete; load-ready staged output  
**Extraction run:** `{RUN_ID}`

## Coverage

| Measure | Rows |
|---|---:|
| Frozen source posts | {len(source_ids)} |
| Posts with text color observations | {len(text_ids)} |
| Posts with processed image observations | {len(image_ids)} |
| Posts with any staged observation | {len(output_rows)} |
| Posts without staged color observation | {len(source_ids - set(output_rows[i]['post_id'] for i in range(len(output_rows))))} |
| Posts with unresolved/ambiguous observations | {unresolved_posts} |
| Stage 4 observation rows consolidated | {len(observations)} |
| Database rows inserted | 0 |

## Output design

The CSV is one row per post and retains the existing `social_post_extractions` fields plus staging audit fields. Text and image evidence are preserved together through `evidence_types`; unresolved observations are retained in `unresolved_observations_json`.

The `detected_color_ids` field contains selected mapped NBS-backed canonical IDs. Ambiguous candidates and failed image items remain in the unresolved audit field and are not silently treated as mapped.

## Validation status

- Every staged row carries the Stage 0 extraction run ID.
- The output has one row per `post_id`.
- No source post is assigned a negative color signal because it lacks a staged color observation.
- Sentiment and fashion-context fields remain blank because this SS2024 process has not yet recomputed those measures.
- The file is ready for schema validation, but not yet approved for database ingestion.

Next stage: Stage 6 — controlled database ingestion after schema and row-count approval.
""",
        encoding="utf-8",
    )
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY source={len(source_ids)} staged_posts={len(output_rows)} text_posts={len(text_ids)} image_posts={len(image_ids)}")


if __name__ == "__main__":
    main()
