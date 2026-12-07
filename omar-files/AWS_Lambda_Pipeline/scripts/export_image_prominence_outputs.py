"""Export one new prominence-enabled workbook/CSV per image platform."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import pandas as pd

from _common import PROJECT_ROOT
from pipeline import aggregate

RUN_ID_DEFAULT = "image-prominence-20261123"
OUT_DIR = PROJECT_ROOT / "Social_Color_Extractions" / "Color_Ext_Pipeline"
IG_SOURCE = OUT_DIR / "Instagram_Images_Color_Ext.csv"
X_SOURCE = OUT_DIR / "X_Images_Color_Ext.csv"
VOGUE_SOURCE = PROJECT_ROOT / "Vogue - scrapped data - image_to_text_conversion_v5_hueaware_iscc_nbs.csv"


def basename_series(frame: pd.DataFrame, col: str) -> pd.Series:
    return frame[col].astype(str).str.replace("\\", "/", regex=False).str.rsplit("/", n=1).str[-1]


def source_map(platform: str) -> pd.DataFrame:
    if platform == "instagram":
        frame = pd.read_csv(IG_SOURCE, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        frame = frame.rename(columns={"post_id": "source_post_id"})
        keep = [c for c in ["source_post_id", "account_name", "account_handle", "post_url", "slide_view_url",
                            "created_at", "season_window", "media_index", "media_kind", "image_url", "local_path",
                            "image_width", "image_height"] if c in frame]
        frame = frame[keep].drop_duplicates("local_path")
    elif platform == "x":
        frame = pd.read_csv(X_SOURCE, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        frame = frame.rename(columns={"tweet_id": "source_post_id"})
        keep = [c for c in ["source_post_id", "account_name", "author_username", "tweet_url", "created_at",
                            "season_window", "media_index", "media_kind", "image_url", "local_path",
                            "image_width", "image_height"] if c in frame]
        frame = frame[keep].drop_duplicates("local_path")
    else:
        frame = pd.read_csv(VOGUE_SOURCE, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        frame = frame.rename(columns={"post_id": "source_post_id"})
        keep = [c for c in ["source_post_id", "year", "season", "account_name", "media_index", "image_url",
                            "post_url", "local_path", "image_width", "image_height"] if c in frame]
        frame = frame[keep].drop_duplicates("local_path")
    frame["_image_filename"] = basename_series(frame, "local_path")
    return frame.drop_duplicates("_image_filename")


def export_platform(run_id: str, platform: str) -> tuple[pd.DataFrame, Path]:
    raw = aggregate.read_all(f"results/{run_id}/image_colors/{platform}/", "part-")
    if raw.empty:
        raise SystemExit(f"No Lambda image results found for {platform} in run {run_id}.")
    raw["_image_filename"] = basename_series(raw, "image_key")
    source = source_map(platform)
    frame = raw.merge(source, on="_image_filename", how="left", suffixes=("", "_source"))
    frame.insert(0, "platform_label", platform.title() if platform != "x" else "X")
    frame = frame.drop(columns=["_image_filename"], errors="ignore")
    # Keep the Lambda columns first, then original source identifiers/URLs and remaining metadata.
    first = [c for c in ["platform_label", "run_id", "method", "platform", "brand", "post_id", "image_key",
                         "source_post_id", "account_name", "account_handle", "author_username", "tweet_url",
                         "post_url", "slide_view_url", "image_url", "local_path", "created_at", "year", "season",
                         "season_window", "media_index", "media_kind", "image_width", "image_height",
                         "garment_coverage", "garment_confidence", "color_rank", "color_id", "color_name",
                         "color_family", "lexicon_hex", "centroid_hex", "centroid_l", "centroid_a", "centroid_b",
                         "proportion", "prominence_score", "delta_e", "adaptive_k", "mask_component_count",
                         "interior_coverage", "lighting_adjustment_strength", "segmentation_quality",
                         "color_confidence", "color_quality_flag", "review_required", "hue_aware_correction_applied",
                         "hue_aware_correction_reason", "cool_pixel_share", "warm_pixel_share", "hue_consistency_flag",
                         "garment_labels", "apparel_score"] if c in frame.columns]
    rest = [c for c in frame.columns if c not in first]
    return frame[first + rest], OUT_DIR / f"{platform.title() if platform != 'x' else 'X'}_Images_Color_Ext_prominence_20261123"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default=RUN_ID_DEFAULT)
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for platform in ("instagram", "x", "vogue"):
        frame, stem = export_platform(args.run_id, platform)
        csv_path = stem.with_suffix(".csv")
        xlsx_path = stem.with_suffix(".xlsx")
        frame.to_csv(csv_path, index=False, encoding="utf-8-sig")
        frame.to_excel(xlsx_path, index=False, engine="openpyxl")
        numeric = frame[["proportion", "garment_confidence", "prominence_score"]].apply(pd.to_numeric, errors="coerce")
        diff = (numeric["proportion"] * numeric["garment_confidence"] - numeric["prominence_score"]).abs().dropna()
        print(f"{platform}: {len(frame):,} color rows | {frame['image_key'].nunique():,} images | "
              f"confidence range {numeric['garment_confidence'].min():.6f}-{numeric['garment_confidence'].max():.6f} | "
              f"prominence formula max error {diff.max() if len(diff) else 0:.8f} | {csv_path.name} | {xlsx_path.name}")


if __name__ == "__main__":
    main()
