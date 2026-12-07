"""Export 2023 Instagram/X Lambda image results with provenance, prominence and ISCC-NBS mapping."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "AWS_Lambda_Pipeline" / "src"))
sys.path.insert(0, str(ROOT / "AWS_Lambda_Pipeline" / "scripts"))
import _common  # noqa: E402,F401  # initializes AWS profile, region, bucket, and project paths
from pipeline import aggregate  # noqa: E402
from add_iscc_nbs_to_prominence_outputs import build_mapping, map_frame  # noqa: E402

OUT = ROOT / "Social_Color_Extractions" / "Color_Ext_Pipeline"


def base_name(path_value: str) -> str:
    return str(path_value).replace("\\", "/").rsplit("/", 1)[-1]


def source_map(platform: str) -> pd.DataFrame:
    rows = []
    if platform == "instagram":
        root = ROOT / "Instagram_Original_Data" / "Instagram_Cleaned_Data"
        for mf in sorted(root.glob("*_cleaned/*instagram_media_apparel_only_SS2024.csv")):
            brand = mf.parent.name[:-8]
            posts_path = mf.parent / f"{brand} - instagram_posts_cleaned_SS2024.csv"
            if not posts_path.exists():
                continue
            media = pd.read_csv(mf, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            posts = pd.read_csv(posts_path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            use = [c for c in ["post_id", "created_at", "season_window", "post_url", "account_handle"] if c in posts.columns]
            joined = media.merge(posts[use].drop_duplicates("post_id"), on="post_id", how="left")
            joined = joined[pd.to_datetime(joined["created_at"], errors="coerce", utc=True).dt.year.eq(2023)]
            for r in joined.to_dict("records"):
                rows.append({
                    "source_post_id": r.get("post_id", ""), "account_name": r.get("scraped_account", brand),
                    "account_handle": r.get("account_handle", r.get("scraped_account", "")),
                    "post_url": r.get("post_url", r.get("slide_view_url", "")),
                    "slide_view_url": r.get("slide_view_url", r.get("post_url", "")),
                    "created_at": r.get("created_at", ""), "season_window": r.get("season_window", "SS2024"),
                    "media_index": r.get("media_index", ""), "media_kind": r.get("media_kind", ""),
                    "image_url": r.get("media_url", ""), "local_path": r.get("local_path", ""),
                    "image_width": r.get("image_width", r.get("width", "")),
                    "image_height": r.get("image_height", r.get("height", "")),
                })
    else:
        root = ROOT / "X_Original_Data" / "X_Image_Data"
        for mf in sorted(root.glob("*/*x_media_apparel_only_SS2024.csv")):
            media = pd.read_csv(mf, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            media = media[pd.to_datetime(media["created_at"], errors="coerce", utc=True).dt.year.eq(2023)]
            for r in media.to_dict("records"):
                rows.append({
                    "source_post_id": r.get("tweet_id", ""), "account_name": r.get("scraped_account", mf.parent.name),
                    "account_handle": r.get("author_username", r.get("scraped_account", "")),
                    "tweet_url": r.get("tweet_url", ""), "created_at": r.get("created_at", ""),
                    "season_window": r.get("season_window", "SS2024"), "media_index": r.get("media_index", ""),
                    "media_kind": r.get("media_kind", ""), "image_url": r.get("image_url", ""),
                    "local_path": r.get("local_path", ""), "image_width": r.get("image_width", ""),
                    "image_height": r.get("image_height", ""),
                })
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame
    frame["_image_filename"] = frame["local_path"].map(base_name)
    return frame.drop_duplicates("_image_filename")


def export_platform(run_id: str, platform: str, ref: dict) -> pd.DataFrame:
    raw = aggregate.read_all(f"results/{run_id}/image_colors/{platform}/", "part-")
    if raw.empty:
        raise SystemExit(f"No Lambda image results found for {platform} in run {run_id}.")
    raw["_image_filename"] = raw["image_key"].map(base_name)
    frame = raw.merge(source_map(platform), on="_image_filename", how="left", suffixes=("", "_source"))
    frame.insert(0, "platform_label", platform.title() if platform != "x" else "X")
    frame["prominence_score"] = pd.to_numeric(frame.get("prominence_score", ""), errors="coerce")
    if "proportion" in frame and "garment_confidence" in frame:
        expected = pd.to_numeric(frame["proportion"], errors="coerce") * pd.to_numeric(frame["garment_confidence"], errors="coerce")
        frame.loc[frame["prominence_score"].isna(), "prominence_score"] = expected[frame["prominence_score"].isna()]
    frame["prominence_score"] = frame["prominence_score"].round(6)
    frame = frame.drop(columns=["_image_filename"], errors="ignore")
    first = [c for c in ["platform_label", "run_id", "method", "platform", "brand", "post_id", "image_key",
        "source_post_id", "account_name", "account_handle", "author_username", "tweet_url", "post_url", "slide_view_url",
        "image_url", "local_path", "created_at", "season_window", "media_index", "media_kind", "image_width", "image_height",
        "garment_coverage", "garment_confidence", "color_rank", "color_id", "color_name", "color_family", "lexicon_hex",
        "centroid_hex", "centroid_l", "centroid_a", "centroid_b", "proportion", "prominence_score", "delta_e", "adaptive_k",
        "mask_component_count", "interior_coverage", "lighting_adjustment_strength", "segmentation_quality", "color_confidence",
        "color_quality_flag", "review_required", "hue_aware_correction_applied", "hue_aware_correction_reason", "cool_pixel_share",
        "warm_pixel_share", "hue_consistency_flag", "garment_labels", "apparel_score"] if c in frame.columns]
    return map_frame(frame[first + [c for c in frame.columns if c not in first]], ref)


def save(frame: pd.DataFrame, stem: Path) -> None:
    frame.to_csv(stem.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    frame.to_excel(stem.with_suffix(".xlsx"), index=False, engine="openpyxl")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    ref, _ = build_mapping()
    frames = {}
    for platform in ("instagram", "x"):
        frame = export_platform(args.run_id, platform, ref)
        frames[platform] = frame
        save(frame, OUT / f"{platform.title() if platform != 'x' else 'X'}_Images_Color_Ext_2023_prominence_{args.run_id}_iscc_nbs")
        prior = OUT / f"{platform.title() if platform != 'x' else 'X'}_Images_Color_Ext_prominence_20261123_iscc_nbs.csv"
        if prior.exists():
            old = pd.read_csv(prior, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            combined = pd.concat([old, frame], ignore_index=True, sort=False)
            key = [c for c in ["platform", "post_id", "image_key", "color_rank"] if c in combined.columns]
            if key: combined = combined.drop_duplicates(key, keep="first")
            save(combined, OUT / f"{platform.title() if platform != 'x' else 'X'}_Images_Color_Ext_prominence_20261123_2023_compiled_iscc_nbs")
        print(f"{platform}: {len(frame):,} color rows | {frame['image_key'].nunique():,} images | prominence populated {frame['prominence_score'].notna().sum():,}")


if __name__ == "__main__":
    main()
