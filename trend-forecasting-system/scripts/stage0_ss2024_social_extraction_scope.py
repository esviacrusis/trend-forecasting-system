"""Stage 0: freeze the SS2024 social extraction source scope."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from config import Config

MANIFEST = ROOT / "files/stage0output_ss2024_social_extraction_source_manifest_20261202.csv"
REPORT = ROOT / "files/stage0output_ss2024_social_extraction_scope_20261202.md"
START = "2023-08-01"
END_EXCLUSIVE = "2023-12-01"
EXPECTED = 16885


def main() -> None:
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT post_id, platform_id, account_id, created_at, post_type,
                       language, is_reply, text_content, media_urls
                FROM social_posts
                WHERE created_at >= %s::timestamptz
                  AND created_at < %s::timestamptz
                ORDER BY created_at, post_id
                """,
                (START, END_EXCLUSIVE),
            )
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
            cur.execute(
                """
                SELECT pipeline_name, count(*)
                FROM runs
                WHERE pipeline_name = 'social_post_extractions_ss2024'
                GROUP BY pipeline_name
                """
            )
            prior_runs = cur.fetchone()
            duplicate_ids = len(rows) - len({row[0] for row in rows})
            if len(rows) != EXPECTED:
                raise ValueError(f"Expected {EXPECTED} source posts, found {len(rows)}.")
            if duplicate_ids:
                raise ValueError(f"Source manifest contains {duplicate_ids} duplicate post IDs.")

            params = {
                "stage": 0,
                "season": "Spring",
                "year": 2024,
                "source_table": "social_posts",
                "target_table": "social_post_extractions",
                "source_window_start": START,
                "source_window_end_exclusive": END_EXCLUSIVE,
                "source_row_count": len(rows),
                "canonical_standard": "ISCC-NBS",
            }
            cur.execute(
                """
                INSERT INTO runs (pipeline_name, params_json, notes)
                VALUES (%s, %s::jsonb, %s)
                RETURNING run_id
                """,
                (
                    "social_post_extractions_ss2024",
                    json.dumps(params),
                    "Stage 0 source freeze; no social_post_extractions rows inserted.",
                ),
            )
            run_id = str(cur.fetchone()[0])
            cur.execute("UPDATE runs SET finished_at = now() WHERE run_id = %s", (run_id,))
            conn.commit()

        manifest_rows = []
        for row in rows:
            record = dict(zip(columns, row))
            text = record.pop("text_content")
            media_urls = record.pop("media_urls")
            record["has_text"] = int(bool(text and str(text).strip()))
            record["media_count"] = len(media_urls or [])
            record["has_media"] = int(bool(media_urls))
            record["extraction_run_id"] = run_id
            for key, value in list(record.items()):
                if hasattr(value, "isoformat"):
                    record[key] = value.isoformat()
            manifest_rows.append(record)

        with MANIFEST.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(manifest_rows[0]))
            writer.writeheader()
            writer.writerows(manifest_rows)

        platforms = {}
        for row in manifest_rows:
            platforms[str(row["platform_id"])] = platforms.get(str(row["platform_id"]), 0) + 1
        text_rows = sum(row["has_text"] for row in manifest_rows)
        media_rows = sum(row["has_media"] for row in manifest_rows)
        neither = sum(not row["has_text"] and not row["has_media"] for row in manifest_rows)
        prior_count = prior_runs[1] if prior_runs else 0
        REPORT.write_text(
            f"""# Stage 0 SS2024 Social-Extraction Scope Freeze

**Execution date:** 2026-12-02  
**Status:** Complete; source manifest frozen

## Frozen scope

| Item | Result |
|---|---|
| Season/year | Spring 2024 |
| Source table | `social_posts` |
| Target table | `social_post_extractions` |
| Source window | 2023-08-01 through 2023-11-30 inclusive |
| Source rows frozen | {len(manifest_rows)} |
| Duplicate post IDs | {duplicate_ids} |
| New extraction run ID | `{run_id}` |
| Prior Stage 0 runs before this run | {prior_count} |
| Canonical standard | ISCC-NBS |

## Source readiness counts

| Measure | Rows |
|---|---:|
| Posts with text | {text_rows} |
| Posts with media | {media_rows} |
| Posts with neither text nor media | {neither} |

Platform counts:

```text
{json.dumps(platforms, sort_keys=True)}
```

## Run boundary

The run record was created and closed for source-scope tracking only. No rows were inserted into `social_post_extractions`.

The frozen manifest is the only authorized Stage 1 input. Subsequent stages must use `extraction_run_id = {run_id}` for lineage.

## Output

`stage0output_ss2024_social_extraction_source_manifest_20261202.csv`

Next stage: Stage 1 — source-text and media readiness.
""",
            encoding="utf-8",
        )
        print(f"RUN_ID {run_id}")
        print(f"WROTE {MANIFEST}")
        print(f"WROTE {REPORT}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
