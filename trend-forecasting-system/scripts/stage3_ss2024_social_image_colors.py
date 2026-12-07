"""Stage 3: extract raw dominant image colors for SS2024 social media."""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import psycopg2
import requests
from PIL import Image
from sklearn.cluster import MiniBatchKMeans
from skimage.color import rgb2lab

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "files/stage3output_ss2024_social_image_colors_20261202.csv"
REPORT = ROOT / "files/stage3output_ss2024_social_image_colors_20261202.md"
RUN_ID = "92f3694f-0159-462c-926f-088bd2e65a23"
START = "2023-08-01"
END = "2023-12-01"

import sys
sys.path.insert(0, str(ROOT))
from config import Config


def load_media_rows() -> list[dict[str, object]]:
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT post_id, media_urls
                FROM social_posts
                WHERE created_at >= %s::timestamptz
                  AND created_at < %s::timestamptz
                  AND media_urls IS NOT NULL
                  AND cardinality(media_urls) > 0
                ORDER BY created_at, post_id
                """,
                (START, END),
            )
            rows = []
            for post_id, media_urls in cur.fetchall():
                for index, url in enumerate(media_urls or []):
                    rows.append({"post_id": post_id, "media_index": index, "media_url": url})
            return rows
    finally:
        conn.close()


def process_media(item: dict[str, object]) -> list[dict[str, object]]:
    post_id = str(item["post_id"])
    media_index = int(item["media_index"])
    url = str(item["media_url"])
    try:
        response = requests.get(url, timeout=20, headers={"User-Agent": "trend-forecast-capstone/1.0"})
        response.raise_for_status()
        image = Image.open(io.BytesIO(response.content)).convert("RGB")
        image.thumbnail((160, 160))
        pixels = np.asarray(image, dtype=np.float32).reshape(-1, 3) / 255.0
        if len(pixels) < 3:
            raise ValueError("image has fewer than three pixels")
        sample = pixels[:: max(1, len(pixels) // 1500)]
        clusters = min(3, len(sample))
        model = MiniBatchKMeans(n_clusters=clusters, random_state=42, n_init=3, batch_size=512)
        labels = model.fit_predict(sample)
        counts = np.bincount(labels, minlength=clusters)
        order = np.argsort(-counts)
        results = []
        for rank, cluster_index in enumerate(order, start=1):
            rgb = np.clip(model.cluster_centers_[cluster_index], 0, 1)
            lab = rgb2lab(rgb.reshape(1, 1, 3)).reshape(3)
            results.append(
                {
                    "post_id": post_id,
                    "extraction_run_id": RUN_ID,
                    "media_url": url,
                    "media_index": media_index,
                    "color_rank": rank,
                    "rgb_r": round(float(rgb[0] * 255), 3),
                    "rgb_g": round(float(rgb[1] * 255), 3),
                    "rgb_b": round(float(rgb[2] * 255), 3),
                    "lab_l": round(float(lab[0]), 3),
                    "lab_a": round(float(lab[1]), 3),
                    "lab_b": round(float(lab[2]), 3),
                    "proportion": round(float(counts[cluster_index] / len(labels)), 6),
                    "image_width": image.width,
                    "image_height": image.height,
                    "image_processing_status": "processed",
                    "evidence_type": "image",
                }
            )
        return results
    except Exception as exc:
        return [{
            "post_id": post_id,
            "extraction_run_id": RUN_ID,
            "media_url": url,
            "media_index": media_index,
            "color_rank": "",
            "rgb_r": "", "rgb_g": "", "rgb_b": "",
            "lab_l": "", "lab_a": "", "lab_b": "",
            "proportion": "", "image_width": "", "image_height": "",
            "image_processing_status": f"failed:{type(exc).__name__}",
            "evidence_type": "image",
        }]


def main() -> None:
    media_rows = load_media_rows()
    output_rows: list[dict[str, object]] = []
    with ThreadPoolExecutor(max_workers=12) as executor:
        futures = [executor.submit(process_media, item) for item in media_rows]
        for future in as_completed(futures):
            output_rows.extend(future.result())
    output_rows.sort(key=lambda row: (str(row["post_id"]), int(row["media_index"]), str(row["color_rank"])))

    fields = [
        "post_id", "extraction_run_id", "media_url", "media_index", "color_rank",
        "rgb_r", "rgb_g", "rgb_b", "lab_l", "lab_a", "lab_b", "proportion",
        "image_width", "image_height", "image_processing_status", "evidence_type",
    ]
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    status = Counter(row["image_processing_status"] for row in output_rows)
    processed_posts = {row["post_id"] for row in output_rows if row["image_processing_status"] == "processed"}
    failed_media = sum(value for key, value in status.items() if str(key).startswith("failed:"))
    REPORT.write_text(
        f"""# Stage 3 SS2024 Social Image-Color Extraction

**Execution date:** 2026-12-02  
**Status:** Complete; raw image-color output only  
**Extraction run:** `{RUN_ID}`

## Method

Available media URLs were downloaded temporarily, converted to RGB, resized for deterministic processing, clustered into up to three dominant colors using MiniBatchKMeans, and converted to CIELAB. Images were not retained after processing. NBS mapping is deferred to Stage 4.

## Results

| Measure | Result |
|---|---:|
| Media items submitted | {len(media_rows)} |
| Posts with processed image output | {len(processed_posts)} |
| Raw color observations written | {len(output_rows) - failed_media} |
| Media items failed | {failed_media} |
| Maximum colors per processed image | 3 |
| NBS mappings assigned in this stage | 0 |
| Database rows inserted | 0 |

## Processing status

```text
{json.dumps(dict(status), ensure_ascii=False)}
```

## Interpretation

- The output contains raw RGB and CIELAB observations, not canonical NBS IDs.
- The full image was analyzed; no garment segmentation model was applied.
- Full-image dominant colors may include backgrounds and should be treated as image-level evidence.
- Failed downloads or decodes remain in the output for audit and are not silently dropped.
- Text and image evidence remain separate until the consolidation stage.

Next stage: Stage 4 — NBS mapping and validation.
""",
        encoding="utf-8",
    )
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY media={len(media_rows)} output_rows={len(output_rows)} status={dict(status)}")


if __name__ == "__main__":
    main()
