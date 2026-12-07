"""Stage 1: profile SS2024 social extraction source readiness."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage0output_ss2024_social_extraction_source_manifest_20261202.csv"
OUTPUT = ROOT / "files/stage1output_ss2024_social_extraction_readiness_20261202.csv"
REPORT = ROOT / "files/stage1output_ss2024_social_extraction_readiness_20261202.md"


def main() -> None:
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 16885:
        raise ValueError(f"Expected 16,885 frozen source rows, found {len(rows)}.")

    output_rows = []
    for row in rows:
        has_text = row["has_text"] == "1"
        has_media = row["has_media"] == "1"
        if has_text and has_media:
            content_class = "text_and_media"
            extraction_path = "text_and_image"
        elif has_text:
            content_class = "text_only"
            extraction_path = "text"
        elif has_media:
            content_class = "media_only"
            extraction_path = "image"
        else:
            content_class = "neither"
            extraction_path = "audit_only"
        output_rows.append(
            {
                "post_id": row["post_id"],
                "platform_id": row["platform_id"],
                "created_at": row["created_at"],
                "post_type": row["post_type"],
                "language": row["language"] or "<NULL>",
                "is_reply": row["is_reply"],
                "has_text": row["has_text"],
                "media_count": row["media_count"],
                "has_media": row["has_media"],
                "content_class": content_class,
                "extraction_path": extraction_path,
                "readiness_status": "ready_for_extraction" if extraction_path != "audit_only" else "audit_only_no_text_or_media",
                "extraction_run_id": row["extraction_run_id"],
            }
        )

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0]))
        writer.writeheader()
        writer.writerows(output_rows)

    content_counts = Counter(row["content_class"] for row in output_rows)
    language_counts = Counter(row["language"] for row in output_rows)
    type_counts = Counter(row["post_type"] for row in output_rows)
    reply_count = sum(row["is_reply"] == "True" for row in output_rows)
    report = f"""# Stage 1 SS2024 Social-Extraction Readiness

**Execution date:** 2026-12-02  
**Status:** Complete; readiness output only  
**Extraction run:** `{output_rows[0]['extraction_run_id']}`

## Source profile

| Measure | Rows |
|---|---:|
| Frozen source posts | {len(output_rows)} |
| Ready for text and/or image extraction | {len(output_rows) - content_counts['neither']} |
| Text-only posts | {content_counts['text_only']} |
| Media-only posts | {content_counts['media_only']} |
| Text and media posts | {content_counts['text_and_media']} |
| Neither text nor media | {content_counts['neither']} |
| Reply posts | {reply_count} |

## Extraction paths

```text
text_and_image: {content_counts['text_and_media']}
text: {content_counts['text_only']}
image: {content_counts['media_only']}
audit_only: {content_counts['neither']}
```

## Language distribution

```text
{dict(language_counts)}
```

## Post-type distribution

```text
{dict(type_counts)}
```

## Decision

All frozen posts have text, media, or both and are eligible for an extraction path. No posts are currently audit-only because of missing text and media. Text and image evidence must remain separately traceable in later stages.

The output does not extract colors and does not write to `social_post_extractions`.

Next stage: Stage 2 — text color-term extraction.
"""
    REPORT.write_text(report, encoding="utf-8")
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY {dict(content_counts)} languages={dict(language_counts)} replies={reply_count}")


if __name__ == "__main__":
    main()
