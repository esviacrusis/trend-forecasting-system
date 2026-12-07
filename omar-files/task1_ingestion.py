import argparse
import os
from urllib.parse import urlparse

import requests

from config import IMAGE_ROOT_DIR
from utils import extract_first_media_url
from workbook_store import CVWorkbookStore


def guess_extension_from_url_or_response(url: str, response: requests.Response) -> str:
    path = urlparse(url).path
    ext = os.path.splitext(path)[1].lower()

    if ext in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}:
        return ext

    content_type = (response.headers.get("Content-Type") or "").lower()
    if "jpeg" in content_type or "jpg" in content_type:
        return ".jpg"
    if "png" in content_type:
        return ".png"
    if "webp" in content_type:
        return ".webp"
    if "bmp" in content_type:
        return ".bmp"

    return ".jpg"


def download_image(url: str, output_path: str) -> str:
    response = requests.get(url, timeout=30, stream=True)
    response.raise_for_status()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    return output_path


def main(workbook_xlsx: str, image_root_dir: str, limit: int | None = None):
    os.makedirs(image_root_dir, exist_ok=True)

    store = CVWorkbookStore(workbook_xlsx)
    rows = store.get_rows_for_ingestion(limit=limit)

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0"
    })

    for _, row in rows.iterrows():
        post_id = str(row["post_id"])

        try:
            media_urls = row.get("media_urls")
            image_url = extract_first_media_url(media_urls)

            if not image_url:
                raise ValueError(f"No usable image URL found in media_urls: {media_urls}")

            # First request to determine extension and fetch bytes
            response = session.get(image_url, timeout=30, stream=True)
            response.raise_for_status()

            ext = guess_extension_from_url_or_response(image_url, response)
            local_image_path = os.path.join(image_root_dir, f"{post_id}{ext}")

            os.makedirs(os.path.dirname(local_image_path), exist_ok=True)
            with open(local_image_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            store.update_ingestion_result(post_id, local_image_path, True, None)
            print(f"[OK] {post_id} -> {local_image_path}")

        except Exception as exc:
            store.update_ingestion_result(post_id, None, False, str(exc))
            print(f"[ERR] {post_id}: {exc}")

    store.log_run("task1_ingestion_complete", processed_rows=len(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook-xlsx", required=True, help="Path to working CV workbook")
    parser.add_argument(
        "--image-root-dir",
        default=IMAGE_ROOT_DIR,
        help=f"Directory to save downloaded images (default: {IMAGE_ROOT_DIR})",
    )
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    main(args.workbook_xlsx, args.image_root_dir, args.limit)