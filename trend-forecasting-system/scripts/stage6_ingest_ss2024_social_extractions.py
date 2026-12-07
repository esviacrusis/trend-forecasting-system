"""Stage 6: controlled ingestion of SS2024 social extraction rows."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import psycopg2
from psycopg2.extras import Json, execute_batch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config
INPUT = ROOT / "files/stage5output_ss2024_social_post_extractions_20261202.csv"
REPORT = ROOT / "files/stage6output_ss2024_social_extractions_ingestion_20261202.md"
RUN_ID = "92f3694f-0159-462c-926f-088bd2e65a23"

TARGET_COLUMNS = [
    "post_id", "extracted_at", "detected_color_terms", "detected_color_ids",
    "sentiment_score", "fashion_context_score", "dominant_colors_lab", "color_proportion",
    "original_color_terms", "normalized_color_terms", "iscc_nbs_numbers", "iscc_nbs_level1",
    "iscc_nbs_level2", "iscc_nbs_level3", "color_mapping_statuses", "color_mapping_confidences",
    "evidence_types", "nbs_mapping_version", "nbs_reference_version", "run_id",
]


def json_list(value: str) -> list:
    return json.loads(value) if value else []


def float_list(value: str) -> list[float]:
    return [float(item) for item in json_list(value) if str(item).strip()]


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        source_rows = list(csv.DictReader(handle))
    if len(source_rows) != 5811:
        raise ValueError(f"Expected 5,811 staged rows, found {len(source_rows)}.")
    if len({row["post_id"] for row in source_rows}) != len(source_rows):
        raise ValueError("Staged file contains duplicate post IDs.")
    if any(row["run_id"] != RUN_ID for row in source_rows):
        raise ValueError("Staged rows contain an unexpected extraction run ID.")

    rows = []
    for row in source_rows:
        rows.append(
            (
                row["post_id"], row["extracted_at"], json_list(row["detected_color_terms"]),
                [int(item) for item in json_list(row["detected_color_ids"])],
                None if not row["sentiment_score"] else float(row["sentiment_score"]),
                None if not row["fashion_context_score"] else float(row["fashion_context_score"]),
                Json(json_list(row["dominant_colors_lab"])), Json(json_list(row["color_proportion"])),
                json_list(row["original_color_terms"]), json_list(row["normalized_color_terms"]),
                [int(item) for item in json_list(row["iscc_nbs_numbers"])],
                json_list(row["iscc_nbs_level1"]), json_list(row["iscc_nbs_level2"]), json_list(row["iscc_nbs_level3"]),
                json_list(row["color_mapping_statuses"]), float_list(row["color_mapping_confidences"]),
                json_list(row["evidence_types"]), row["nbs_mapping_version"], row["nbs_reference_version"], RUN_ID,
            )
        )

    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM social_post_extractions WHERE run_id = %s::uuid", (RUN_ID,))
            prior_count = cur.fetchone()[0]
            cur.execute(
                """
                SELECT count(*)
                FROM social_posts p
                JOIN (SELECT DISTINCT post_id FROM social_post_extractions WHERE run_id = %s::uuid) e
                  ON e.post_id = p.post_id
                """,
                (RUN_ID,),
            )
            prior_fk_count = cur.fetchone()[0]
            if prior_count:
                raise ValueError(f"Run already has {prior_count} target rows; ingestion stopped for safety.")
            cur.execute("SELECT count(*) FROM social_posts WHERE post_id = ANY(%s)", ([row[0] for row in rows],))
            source_fk_count = cur.fetchone()[0]
            if source_fk_count != len(rows):
                raise ValueError(f"Only {source_fk_count} of {len(rows)} staged post IDs exist in social_posts.")

            sql = """
                INSERT INTO social_post_extractions (
                    post_id, extracted_at, detected_color_terms, detected_color_ids,
                    sentiment_score, fashion_context_score, dominant_colors_lab, color_proportion,
                    original_color_terms, normalized_color_terms, iscc_nbs_numbers,
                    iscc_nbs_level1, iscc_nbs_level2, iscc_nbs_level3, color_mapping_statuses,
                    color_mapping_confidences, evidence_types, nbs_mapping_version,
                    nbs_reference_version, run_id
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (post_id, extracted_at) DO UPDATE SET
                    detected_color_terms = EXCLUDED.detected_color_terms,
                    detected_color_ids = EXCLUDED.detected_color_ids,
                    sentiment_score = EXCLUDED.sentiment_score,
                    fashion_context_score = EXCLUDED.fashion_context_score,
                    dominant_colors_lab = EXCLUDED.dominant_colors_lab,
                    color_proportion = EXCLUDED.color_proportion,
                    original_color_terms = EXCLUDED.original_color_terms,
                    normalized_color_terms = EXCLUDED.normalized_color_terms,
                    iscc_nbs_numbers = EXCLUDED.iscc_nbs_numbers,
                    iscc_nbs_level1 = EXCLUDED.iscc_nbs_level1,
                    iscc_nbs_level2 = EXCLUDED.iscc_nbs_level2,
                    iscc_nbs_level3 = EXCLUDED.iscc_nbs_level3,
                    color_mapping_statuses = EXCLUDED.color_mapping_statuses,
                    color_mapping_confidences = EXCLUDED.color_mapping_confidences,
                    evidence_types = EXCLUDED.evidence_types,
                    nbs_mapping_version = EXCLUDED.nbs_mapping_version,
                    nbs_reference_version = EXCLUDED.nbs_reference_version,
                    run_id = EXCLUDED.run_id
            """
            execute_batch(cur, sql, rows, page_size=200)
            cur.execute("SELECT count(*) FROM social_post_extractions WHERE run_id = %s::uuid", (RUN_ID,))
            inserted_count = cur.fetchone()[0]
            if inserted_count != len(rows):
                raise ValueError(f"Post-ingestion count is {inserted_count}; expected {len(rows)}.")
            cur.execute(
                """
                UPDATE runs
                SET params_json = params_json || %s::jsonb,
                    notes = notes || ' Stage 6 ingestion completed; 5,811 post-level rows loaded.'
                WHERE run_id = %s::uuid
                """,
                (json.dumps({"stage6_ingestion_rows": inserted_count, "target_table": "social_post_extractions"}), RUN_ID),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    REPORT.write_text(
        f"""# Stage 6 SS2024 Social-Extraction Ingestion

**Execution date:** 2026-12-02  
**Status:** Complete; controlled ingestion successful  
**Extraction run:** `{RUN_ID}`

## Ingestion results

| Check | Result |
|---|---:|
| Staged rows validated | {len(rows)} |
| Duplicate staged post IDs | 0 |
| Staged run ID matches target run | Pass |
| Source `social_posts` foreign-key matches | {len(rows)} |
| Prior rows for this run before ingestion | {prior_count} |
| Rows inserted/upserted | {len(rows)} |
| Target rows after ingestion | {inserted_count} |

## Target boundary

Rows were loaded into `social_post_extractions` using the existing table schema. The ingestion preserved text/image evidence, NBS arrays, mapping statuses, confidence arrays, reference versions, and the dedicated run ID.

The 11,074 source posts without staged color observations were not inserted as extraction rows and were not treated as negative color signals.

## Database effect

- `social_post_extractions`: 5,811 rows loaded for this SS2024 extraction run.
- `social_posts`: unchanged.
- `engineered_features`: unchanged.
- Existing SS2025 extraction runs: unchanged.
- The run record was updated with Stage 6 ingestion counts.

## Limitations retained

- Sentiment and fashion-context scores remain null for these rows.
- 255 media download failures remain represented in the staged audit, not as successful image colors.
- Ambiguous NBS mappings remain flagged and were not force-resolved.
- Full-image colors may include background colors because garment segmentation was not applied.

SS2024 social extraction ingestion is complete. The next downstream activity is post-ingestion validation and, only after approval, rebuilding SS2024 platform signals/features.
""",
        encoding="utf-8",
    )
    print(f"INGESTED {len(rows)}")
    print(f"WROTE {REPORT}")


if __name__ == "__main__":
    main()
