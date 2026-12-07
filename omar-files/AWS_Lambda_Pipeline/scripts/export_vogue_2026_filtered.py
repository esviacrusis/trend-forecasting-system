"""Export only the authoritative Vogue Spring 2026 images from an existing Lambda run."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
PIPELINE_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = PIPELINE_DIR.parent
sys.path.insert(0, str(PIPELINE_DIR / "src"))
sys.path.insert(0, str(SCRIPT_DIR))

import _common  # noqa: E402,F401  # sets the configured bucket/region
from pipeline import aggregate  # noqa: E402


SOURCE = PROJECT_ROOT / "outputs" / "2026" / "Spring" / "all_spring_2026" / "vogue_spring_2026_pre_color_workbook.xlsx"
OUT_DIR = PROJECT_ROOT / "Social_Color_Extractions" / "Color_Ext_Pipeline"


def basename(series: pd.Series) -> pd.Series:
    return series.astype(str).str.replace("\\", "/", regex=False).str.rsplit("/", n=1).str[-1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default="vogue-ss2026-20261203")
    args = ap.parse_args()

    source = pd.read_excel(SOURCE, sheet_name="source_cleaned", dtype=str).fillna("")
    source["_image_filename"] = basename(source["image_local_path"])
    source = source.drop_duplicates("_image_filename")
    allowed = set(source["_image_filename"])

    raw = aggregate.read_all(f"results/{args.run_id}/image_colors/vogue/", "part-")
    if raw.empty:
        raise SystemExit("No Vogue Lambda results were found for this run.")
    raw["_image_filename"] = basename(raw["image_key"])
    extra = sorted(set(raw["_image_filename"]) - allowed)
    raw = raw[raw["_image_filename"].isin(allowed)].copy()

    source_keep = [
        c for c in ["post_id", "brand_name", "year", "season", "season_window", "look_number",
                    "collection_url", "image_url_orig", "image_local_path", "image_width", "image_height"]
        if c in source.columns
    ]
    source_part = source[["_image_filename"] + source_keep]
    frame = raw.merge(source_part, on="_image_filename", how="left", suffixes=("", "_source"))
    frame.insert(0, "platform_label", "Vogue")
    frame = frame.drop(columns=["_image_filename"], errors="ignore")

    first = [c for c in [
        "platform_label", "run_id", "method", "platform", "brand", "post_id", "image_key",
        "brand_name", "year", "season", "season_window", "look_number", "collection_url",
        "image_url_orig", "image_local_path", "image_width", "image_height", "garment_coverage",
        "garment_confidence", "color_rank", "color_id", "color_name", "color_family", "lexicon_hex",
        "centroid_hex", "centroid_l", "centroid_a", "centroid_b", "proportion", "prominence_score",
        "delta_e", "adaptive_k", "segmentation_quality", "color_confidence", "color_quality_flag",
        "review_required", "hue_aware_correction_applied", "hue_aware_correction_reason",
    ] if c in frame.columns]
    rest = [c for c in frame.columns if c not in first]
    frame = frame[first + rest]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stem = OUT_DIR / f"Vogue_Images_Color_Ext_prominence_{args.run_id}_filtered"
    frame.to_csv(stem.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    frame.to_excel(stem.with_suffix(".xlsx"), index=False, engine="openpyxl")
    print(f"Exported {len(frame):,} color rows for {frame['image_key'].nunique():,} source images.")
    print(f"Excluded {len(extra):,} unmatched Lambda image keys.")
    print(stem.with_suffix(".xlsx"))


if __name__ == "__main__":
    main()
