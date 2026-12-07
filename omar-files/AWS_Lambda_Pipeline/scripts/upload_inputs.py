"""One-way upload of local project data to the pipeline bucket (inputs/). Local files are only read.

  lexicon  Social_Color_Extractions/color_terms.csv + color_stop_phrases.csv  -> inputs/lexicon/
  model    models/segformer_b2_clothes.onnx (garment segmentation)            -> inputs/models/
  posts    social_sources.load_posts() per platform x brand (same loader as local Step 1)
           -> inputs/posts/<platform>/<brand>.csv.gz
           X posts additionally get n_apparel_images / post_has_apparel_image from the X apparel-only sheets.
  images   apparel-only images listed in the brand apparel sheets -> inputs/images/<platform>/<brand>/
           plus _index.csv.gz per brand. Images are downscaled to --max-side (0 = upload originals).
           vogue: runway looks from outputs/<year>/<Spring|Fall>/<Brand> - RTW - <year>/images/
           (season_window SS<year> / FW<year>, no created_at).

Resumable: uploaded images are recorded in state/uploaded_images.csv (key, size, mtime) and skipped on rerun
unless the local file changed. Posts and lexicon objects are only rewritten when their content hash changes.

Usage:
  python scripts/upload_inputs.py                          # everything
  python scripts/upload_inputs.py --what posts lexicon
  python scripts/upload_inputs.py --what images --platform x --brand Gucci --limit-per-brand 50
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from _common import CONFIG, PIPELINE_DIR, PROJECT_ROOT, SOCIAL_SRC, STATE_DIR, ensure_inside_pipeline

import pandas as pd  # noqa: E402
from botocore.exceptions import ClientError  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402

import social_sources as ss  # noqa: E402  (read-only use of the local loaders)
from pipeline import layout, s3io  # noqa: E402

IG_CLEANED = PROJECT_ROOT / "Instagram_Original_Data" / "Instagram_Cleaned_Data"
X_IMAGES = PROJECT_ROOT / "X_Original_Data" / "X_Image_Data"
VOGUE_ROOT = PROJECT_ROOT / "outputs"
VOGUE_SEASONS = {"Spring": "SS", "Fall": "FW"}
STATE_FILE = ensure_inside_pipeline(STATE_DIR / "uploaded_images.csv")
STATE_COLUMNS = ["key", "size", "mtime_ns", "uploaded_at_utc"]
INDEX_COLUMNS = ["platform", "brand", "post_id", "image_key", "created_at", "season_window", "apparel_score",
                 "source_file"]
JPEG_QUALITY = 90


# ----------------------------------------------------------------------------- helpers

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def put_if_changed(key: str, data: bytes, content_type: str) -> bool:
    digest = sha256(data)
    try:
        head = s3io.client().head_object(Bucket=s3io.pipeline_bucket(), Key=key)
        if head.get("Metadata", {}).get("sha256") == digest:
            return False
    except ClientError as exc:
        if exc.response["Error"]["Code"] not in ("404", "NoSuchKey", "NotFound"):
            raise
    s3io.write_bytes(key, data, content_type, Metadata={"sha256": digest})
    return True


def selected(name: str, wanted: list[str] | None) -> bool:
    return not wanted or name in wanted or layout.slug(name) in {layout.slug(w) for w in wanted}


# ----------------------------------------------------------------------------- lexicon

def upload_lexicon() -> None:
    for name in ("color_terms.csv", "color_stop_phrases.csv"):
        changed = put_if_changed(layout.lexicon_key(name), (SOCIAL_SRC / name).read_bytes(), "text/csv")
        print(f"[lexicon] {name}: {'uploaded' if changed else 'unchanged'}")


# ----------------------------------------------------------------------------- model

def upload_model() -> None:
    from pipeline.garment_mask import DEFAULT_MODEL_KEY
    path = PIPELINE_DIR / "models" / Path(DEFAULT_MODEL_KEY).name
    if not path.is_file():
        raise SystemExit(f"{path} not found; download it from "
                         "https://huggingface.co/mattmdjaga/segformer_b2_clothes/resolve/main/onnx/model.onnx")
    changed = put_if_changed(DEFAULT_MODEL_KEY, path.read_bytes(), "application/octet-stream")
    print(f"[model] {path.name}: {'uploaded' if changed else 'unchanged'}")


# ----------------------------------------------------------------------------- posts

def x_apparel_counts() -> dict[str, pd.Series]:
    """X brand display name -> apparel image count per tweet_id."""
    counts = {}
    for folder in sorted(p for p in X_IMAGES.iterdir() if p.is_dir()):
        sheet = ss.find_one(folder, "* - x_media_apparel_only_*.csv")
        if sheet is None:
            continue
        ids = pd.read_csv(sheet, dtype={"tweet_id": str}, usecols=["tweet_id"], encoding="utf-8-sig")["tweet_id"]
        counts[ss.X_BRAND_NAMES.get(folder.name, folder.name)] = ids.value_counts()
    return counts


def serialize_posts(df: pd.DataFrame) -> pd.DataFrame:
    out = df[ss.POST_COLUMNS + ["text"]].copy()
    out["hashtags"] = df["hashtags"].map(lambda tags: ";".join(str(t) for t in tags))
    return out


def upload_posts(platforms: list[str], brands: list[str] | None) -> None:
    apparel = x_apparel_counts() if "x" in platforms else {}
    for platform in platforms:
        for brand in ss.list_brands(platform):
            if not selected(brand, brands):
                continue
            try:
                df, _ = ss.load_posts(platform, brand)
            except (OSError, KeyError, ValueError, pd.errors.ParserError) as exc:
                print(f"[posts] {platform}/{brand}: SKIPPED, could not load ({exc})", file=sys.stderr)
                continue
            if platform == "x" and brand in apparel:
                df["n_apparel_images"] = df["post_id"].map(apparel[brand]).fillna(0).astype(int)
                df["post_has_apparel_image"] = df["n_apparel_images"] > 0
            data = s3io.csv_bytes(serialize_posts(df), gz=True)
            changed = put_if_changed(layout.posts_key(platform, brand), data, "application/gzip")
            print(f"[posts] {platform}/{brand}: {len(df)} posts, {'uploaded' if changed else 'unchanged'}")


# ----------------------------------------------------------------------------- images

def instagram_sheets(year: int | None = None) -> list[tuple[str, pd.DataFrame]]:
    sheets = []
    for folder in sorted(IG_CLEANED.glob("*_cleaned")):
        apparel_csv = ss.find_one(folder, "* - instagram_media_apparel_only_*.csv")
        posts_csv = ss.find_one(folder, "* - instagram_posts_cleaned_*.csv")
        if apparel_csv is None or posts_csv is None:
            continue
        brand = folder.name[: -len("_cleaned")]
        ap = pd.read_csv(apparel_csv, dtype=str, encoding="utf-8-sig", keep_default_na=False)
        posts = pd.read_csv(posts_csv, dtype=str, encoding="utf-8-sig", keep_default_na=False,
                            usecols=["post_id", "created_at", "season_window"])
        ap = ap.merge(posts.drop_duplicates("post_id"), on="post_id", how="left")
        if year is not None:
            ap = ap[pd.to_datetime(ap["created_at"], errors="coerce", utc=True).dt.year.eq(year)].copy()
        sheets.append((brand, ap[["post_id", "created_at", "season_window", "apparel_score", "local_path"]]))
    return sheets


def x_sheets(year: int | None = None) -> list[tuple[str, pd.DataFrame]]:
    sheets = []
    for folder in sorted(p for p in X_IMAGES.iterdir() if p.is_dir()):
        sheet = ss.find_one(folder, "* - x_media_apparel_only_*.csv")
        if sheet is None:
            continue
        ap = pd.read_csv(sheet, dtype=str, encoding="utf-8-sig", keep_default_na=False)
        ap = ap.rename(columns={"tweet_id": "post_id"})
        if year is not None:
            ap = ap[pd.to_datetime(ap["created_at"], errors="coerce", utc=True).dt.year.eq(year)].copy()
        sheets.append((ss.X_BRAND_NAMES.get(folder.name, folder.name),
                       ap[["post_id", "created_at", "season_window", "apparel_score", "local_path"]]))
    return sheets


def vogue_sheets() -> list[tuple[str, pd.DataFrame]]:
    """Runway looks from outputs/<year>/<Spring|Fall>/<Brand> - RTW - <year>/images/, one sheet per brand
    (all seasons). Folders without images/ (e.g. collective_analysis) are skipped."""
    rows = []
    for season_dir in sorted(p for year in VOGUE_ROOT.glob("[0-9][0-9][0-9][0-9]") for p in year.iterdir()
                             if p.is_dir() and p.name in VOGUE_SEASONS):
        year = season_dir.parent.name
        for brand_dir in sorted(season_dir.glob("* - RTW - *")):
            images = brand_dir / "images"
            if not images.is_dir():
                continue
            brand = brand_dir.name.split(" - RTW - ")[0].strip()
            for path in sorted(images.iterdir()):
                if path.suffix.lower() in (".jpg", ".jpeg"):
                    rows.append({"brand": brand, "post_id": path.stem, "created_at": "",
                                 "season_window": VOGUE_SEASONS[season_dir.name] + year, "apparel_score": "",
                                 "local_path": str(path.relative_to(PROJECT_ROOT))})
    # The consolidated Spring 2026 scrape is stored in one folder rather than
    # one folder per brand. Read its prepared workbook so Lambda still gets
    # the correct brand and season metadata without copying images.
    prepared = VOGUE_ROOT / "2026" / "Spring" / "all_spring_2026" / "vogue_spring_2026_pre_color_workbook.xlsx"
    if prepared.is_file():
        prepared_df = pd.read_excel(prepared, sheet_name="source_cleaned", dtype=str).fillna("")
        for row in prepared_df.itertuples(index=False):
            rows.append({"brand": row.brand_name, "post_id": row.post_id, "created_at": "",
                         "season_window": "SS2026", "apparel_score": "",
                         "local_path": row.image_local_path})
    frame = pd.DataFrame(rows)
    only_season = os.environ.get("VOGUE_ONLY_SEASON", "").strip()
    if only_season and not frame.empty:
        frame = frame[frame["season_window"].eq(only_season)].copy()
    return [(brand, g.drop(columns="brand")) for brand, g in frame.groupby("brand")] if rows else []


class UploadState:
    def __init__(self, path: Path):
        self.path = path
        self.lock = threading.Lock()
        self.done: dict[str, tuple[int, int]] = {}
        if path.exists():
            for row in csv.DictReader(path.open(encoding="utf-8", newline="")):
                self.done[row["key"]] = (int(row["size"]), int(row["mtime_ns"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        new_file = not path.exists()
        self.fh = path.open("a", encoding="utf-8", newline="")
        self.writer = csv.DictWriter(self.fh, fieldnames=STATE_COLUMNS)
        if new_file:
            self.writer.writeheader()

    def is_current(self, key: str, stat) -> bool:
        return self.done.get(key) == (stat.st_size, stat.st_mtime_ns)

    def record(self, key: str, stat) -> None:
        with self.lock:
            self.done[key] = (stat.st_size, stat.st_mtime_ns)
            self.writer.writerow({"key": key, "size": stat.st_size, "mtime_ns": stat.st_mtime_ns,
                                  "uploaded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
            self.fh.flush()

    def close(self) -> None:
        self.fh.close()


def encode_image(path: Path, max_side: int) -> bytes:
    data = path.read_bytes()
    if max_side <= 0:
        return data
    with Image.open(io.BytesIO(data)) as im:
        if max(im.size) <= max_side:
            return data
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=JPEG_QUALITY, optimize=True)
        return buf.getvalue()


def upload_one(path: Path, key: str, max_side: int) -> None:
    s3io.write_bytes(key, encode_image(path, max_side), "image/jpeg")


def upload_images(platforms: list[str], brands: list[str] | None, max_side: int, workers: int,
                  limit_per_brand: int | None, year: int | None = None) -> None:
    state = UploadState(STATE_FILE)
    try:
        for platform in platforms:
            if platform == "instagram":
                sheets = instagram_sheets(year)
            elif platform == "x":
                sheets = x_sheets(year)
            else:
                sheets = vogue_sheets()
            for brand, sheet in sheets:
                if selected(brand, brands):
                    upload_brand_images(platform, brand, sheet, state, max_side, workers, limit_per_brand)
    finally:
        state.close()


def upload_brand_images(platform: str, brand: str, sheet: pd.DataFrame, state: UploadState, max_side: int,
                        workers: int, limit_per_brand: int | None) -> None:
    prefix = layout.image_prefix(platform, brand)
    sheet = sheet.drop_duplicates("local_path")
    if limit_per_brand:
        sheet = sheet.head(limit_per_brand)

    index_rows, pending, missing = [], [], 0
    for row in sheet.itertuples(index=False):
        path = PROJECT_ROOT / Path(row.local_path.replace("\\", "/"))
        if not path.is_file():
            missing += 1
            continue
        key = prefix + path.name
        index_rows.append({"platform": platform, "brand": brand, "post_id": row.post_id, "image_key": key,
                           "created_at": row.created_at, "season_window": row.season_window,
                           "apparel_score": row.apparel_score, "source_file": row.local_path})
        stat = path.stat()
        if not state.is_current(key, stat):
            pending.append((path, key, stat))

    failed = set()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(upload_one, path, key, max_side): (key, stat) for path, key, stat in pending}
        for n, fut in enumerate(as_completed(futures), start=1):
            key, stat = futures[fut]
            try:
                fut.result()
                state.record(key, stat)
            except (OSError, ClientError, ValueError) as exc:
                failed.add(key)
                print(f"[images] {platform}/{brand}: FAILED {key} ({exc})", file=sys.stderr)
            if n % 200 == 0:
                print(f"[images] {platform}/{brand}: {n}/{len(pending)} uploaded", flush=True)

    index = pd.DataFrame([r for r in index_rows if r["image_key"] not in failed], columns=INDEX_COLUMNS)
    s3io.write_csv(index, layout.image_index_key(platform, brand))
    print(f"[images] {platform}/{brand}: index {len(index)} images | new uploads {len(pending) - len(failed)}"
          f" | failed {len(failed)} | missing local files {missing}", flush=True)


# ----------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--what", nargs="+", choices=["lexicon", "model", "posts", "images"],
                    default=["lexicon", "model", "posts", "images"])
    ap.add_argument("--platform", nargs="+", choices=list(layout.IMAGE_PLATFORMS),
                    default=list(layout.IMAGE_PLATFORMS))
    ap.add_argument("--brand", action="append", help="brand display name or slug (repeatable); default all")
    ap.add_argument("--max-side", type=int, default=1024, help="downscale longest side (0 = originals)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit-per-brand", type=int, default=None)
    ap.add_argument("--year", type=int, default=None, help="only upload social media rows whose created_at year matches")
    args = ap.parse_args()

    print(f"bucket: {CONFIG['bucket']} (one-way upload; local files are read only)")
    if "lexicon" in args.what:
        upload_lexicon()
    if "model" in args.what:
        upload_model()
    if "posts" in args.what:
        upload_posts([p for p in args.platform if p in layout.PLATFORMS], args.brand)
    if "images" in args.what:
        upload_images(args.platform, args.brand, args.max_side, args.workers, args.limit_per_brand, args.year)
    return 0


if __name__ == "__main__":
    sys.exit(main())
