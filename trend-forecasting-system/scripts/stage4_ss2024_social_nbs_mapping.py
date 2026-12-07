"""Stage 4: map SS2024 social text/image observations to NBS."""

from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
TEXT_INPUT = ROOT / "files/stage2output_ss2024_social_text_color_terms_20261202.csv"
IMAGE_INPUT = ROOT / "files/stage3output_ss2024_social_image_colors_20261202.csv"
OUTPUT = ROOT / "files/stage4output_ss2024_social_extractions_nbs_mapped_20261202.csv"
REPORT = ROOT / "files/stage4output_ss2024_social_extractions_nbs_mapped_20261202.md"
RUN_ID = "92f3694f-0159-462c-926f-088bd2e65a23"
sys.path.insert(0, str(ROOT))
from config import Config


def load_canonical() -> dict[str, dict[str, object]]:
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT color_id, iscc_nbs_number, canonical_name, iscc_nbs_level1,
                       iscc_nbs_level2, iscc_nbs_level3, lab_l, lab_a, lab_b,
                       nbs_reference_version, nbs_mapping_version
                FROM color_canonical
                WHERE status = 'active'
                ORDER BY color_id
                """
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    return {
        str(row[0]): {
            "color_id": str(row[0]), "nbs_number": str(row[1]), "canonical_name": row[2],
            "level1": row[3], "level2": row[4], "level3": row[5],
            "lab_l": float(row[6]), "lab_a": float(row[7]), "lab_b": float(row[8]),
            "reference_version": row[9], "mapping_version": row[10],
        }
        for row in rows
    }


def base_row(post_id: str, evidence_type: str) -> dict[str, object]:
    return {
        "post_id": post_id, "extraction_run_id": RUN_ID, "evidence_type": evidence_type,
        "raw_color_term": "", "normalized_color_term": "", "media_url": "", "media_index": "",
        "color_rank": "", "rgb_r": "", "rgb_g": "", "rgb_b": "", "lab_l": "", "lab_a": "", "lab_b": "",
        "proportion": "", "nbs_number": "", "nbs_color_id": "", "nbs_level1": "", "nbs_level2": "",
        "nbs_level3": "", "nbs_candidate_numbers": "", "nbs_candidate_color_ids": "",
        "nbs_candidate_names": "", "nbs_mapping_status": "", "nbs_mapping_confidence": "",
        "nbs_distance_lab": "", "nbs_mapping_method": "", "nbs_reference_version": "",
        "nbs_mapping_version": "",
    }


def main() -> None:
    canonical = load_canonical()
    if len(canonical) != 267:
        raise ValueError(f"Expected 267 active NBS canonical rows, found {len(canonical)}.")
    by_nbs_number = {row["nbs_number"]: row for row in canonical.values()}
    output_rows: list[dict[str, object]] = []
    text_status = Counter()
    image_status = Counter()

    with TEXT_INPUT.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            out = base_row(row["post_id"], "text")
            out.update({
                "raw_color_term": row["raw_color_term"],
                "normalized_color_term": row["normalized_color_term"],
                "nbs_candidate_numbers": row["nbs_candidate_numbers"],
                "nbs_candidate_color_ids": row["nbs_candidate_color_ids"],
                "nbs_candidate_names": row["nbs_candidate_names"],
                "nbs_mapping_method": "nbs_vocabulary_exact_term",
            })
            candidate_ids = json.loads(row["nbs_candidate_color_ids"])
            if row["term_mapping_status"] == "single_nbs_candidate" and candidate_ids:
                color = canonical[str(candidate_ids[0])]
                out.update({
                    "nbs_number": color["nbs_number"], "nbs_color_id": color["color_id"],
                    "nbs_level1": color["level1"], "nbs_level2": color["level2"], "nbs_level3": color["level3"],
                    "nbs_mapping_status": "mapped", "nbs_mapping_confidence": "1.0",
                    "nbs_reference_version": color["reference_version"], "nbs_mapping_version": color["mapping_version"],
                })
                text_status["mapped"] += 1
            else:
                out["nbs_mapping_status"] = "ambiguous"
                text_status["ambiguous"] += 1
            output_rows.append(out)

    with IMAGE_INPUT.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            out = base_row(row["post_id"], "image")
            out.update({key: row.get(key, "") for key in [
                "media_url", "media_index", "color_rank", "rgb_r", "rgb_g", "rgb_b", "lab_l", "lab_a", "lab_b", "proportion",
            ]})
            out["nbs_mapping_method"] = "nearest_canonical_lab_centroid"
            if row["image_processing_status"] != "processed":
                out["nbs_mapping_status"] = "image_processing_failed"
                image_status["image_processing_failed"] += 1
                output_rows.append(out)
                continue
            lab = [float(row["lab_l"]), float(row["lab_a"]), float(row["lab_b"])]
            distances = sorted(
                [
                    (
                        math.sqrt(
                            sum(
                                (lab[index] - float(color[key])) ** 2
                                for index, key in enumerate(["lab_l", "lab_a", "lab_b"])
                            )
                        ),
                        color,
                    )
                    for color in canonical.values()
                ],
                key=lambda item: item[0],
            )
            distance, nearest = distances[0]
            second_distance = distances[1][0]
            margin = second_distance - distance
            status = "ambiguous" if margin < 2.0 else "mapped"
            confidence = max(0.0, min(1.0, 1.0 / (1.0 + distance / 20.0)))
            out.update({
                "nbs_number": nearest["nbs_number"], "nbs_color_id": nearest["color_id"],
                "nbs_level1": nearest["level1"], "nbs_level2": nearest["level2"], "nbs_level3": nearest["level3"],
                "nbs_mapping_status": status, "nbs_mapping_confidence": f"{confidence:.6f}",
                "nbs_distance_lab": f"{distance:.6f}", "nbs_reference_version": nearest["reference_version"],
                "nbs_mapping_version": nearest["mapping_version"],
            })
            image_status[status] += 1
            output_rows.append(out)

    fields = list(base_row("", "").keys())
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    REPORT.write_text(
        f"""# Stage 4 SS2024 Social NBS Mapping and Validation

**Execution date:** 2026-12-02  
**Status:** Complete; mapped staging output only  
**Extraction run:** `{RUN_ID}`

## Method

- Text observations use exact matching to the NBS vocabulary and stored canonical synonyms.
- Image observations use nearest active NBS CIELAB centroid.
- Image ambiguity is flagged when the nearest and second-nearest centroid distances differ by less than 2 LAB units.
- Original terms, candidate IDs, LAB distance, mapping confidence, and NBS reference versions are retained.

## Results

| Evidence | Observations | Mapped | Ambiguous | Failed |
|---|---:|---:|---:|---:|
| Text | {sum(text_status.values())} | {text_status['mapped']} | {text_status['ambiguous']} | 0 |
| Image | {sum(image_status.values())} | {image_status['mapped']} | {image_status['ambiguous']} | {image_status['image_processing_failed']} |
| **Total** | **{len(output_rows)}** | **{text_status['mapped'] + image_status['mapped']}** | **{text_status['ambiguous'] + image_status['ambiguous']}** | **{image_status['image_processing_failed']}** |

## NBS alignment

- Active canonical rows validated: 267.
- Canonical standard: ISCC-NBS only.
- NBS level 1, level 2, and level 3 are populated for selected mappings.
- Text terms with multiple possible NBS candidates remain `ambiguous` rather than being force-resolved.
- Image mappings retain nearest-centroid LAB distance for later review.

## Limitations

- Image colors were derived from full images without garment segmentation.
- A nearest centroid is an image-color approximation, not a human-confirmed garment-color label.
- Ambiguous and failed observations remain in the staged output for audit.
- No database rows were inserted.

Next stage: Stage 5 — consolidate text and image observations by post and validate extraction coverage.
""",
        encoding="utf-8",
    )
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY text={dict(text_status)} image={dict(image_status)} total={len(output_rows)}")


if __name__ == "__main__":
    main()
