"""Shared aggregation of a run's text and image results into color signals over any period keys.

text signal (per keys x color, zero-filled over all lexicon colors):
  posts_total, post_count, share_of_posts, mention_count, weighted_mentions, engagement_sum,
  apparel_context_posts (clothing word near the color), apparel_image_posts (post has a CLIP-apparel image),
  apparel_both_posts (both)
image signal (garment pixels only):
  images_total, image_count (images whose garment palette contains the color), proportion_sum,
  share_of_pixels (= proportion_sum / images_total), dominant_count (color is the largest garment color)
brand = "ALL" rows are the platform totals.
"""
from __future__ import annotations

import pandas as pd

from . import layout, s3io

TEXT_METRICS = ["post_count", "mention_count", "weighted_mentions", "engagement_sum", "apparel_context_posts",
                "apparel_image_posts", "apparel_both_posts"]
IMAGE_METRICS = ["image_count", "proportion_sum", "dominant_count"]
COLOR_COLUMNS = ["color_id", "color_name", "color_family"]


def as_bool(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().eq("true")


def read_all(prefix: str, name: str) -> pd.DataFrame:
    keys = [k for k in s3io.list_keys(prefix, ".csv.gz") if k.rsplit("/", 1)[-1].startswith(name)]
    frames = [s3io.read_csv(k, dtype={"post_id": str, "season_window": str}) for k in keys]
    frames = [f for f in frames if not f.empty]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def load_text(run_id: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    prefix = f"{layout.run_prefix(run_id)}text_colors/"
    return read_all(prefix, "posts_color_summary"), read_all(prefix, "color_mentions")


def load_images(run_id: str) -> pd.DataFrame:
    return read_all(f"{layout.run_prefix(run_id)}image_colors/", "part-")


def with_platform_total(frame: pd.DataFrame) -> pd.DataFrame:
    return pd.concat([frame, frame.assign(brand="ALL")], ignore_index=True)


def zero_fill(totals: pd.DataFrame, agg: pd.DataFrame, colors: pd.DataFrame, keys: list[str],
              metrics: list[str]) -> pd.DataFrame:
    grid = totals.merge(colors[COLOR_COLUMNS], how="cross")
    out = grid.merge(agg, on=keys + ["color_id"], how="left")
    out[metrics] = out[metrics].fillna(0)
    return out


def text_signal(posts: pd.DataFrame, mentions: pd.DataFrame, keys: list[str], colors: pd.DataFrame) -> pd.DataFrame:
    """posts / mentions must already carry the period column named in keys."""
    posts = with_platform_total(posts.dropna(subset=keys))
    totals = posts.groupby(keys).agg(posts_total=("post_id", "nunique")).reset_index()
    if mentions.empty:
        agg = pd.DataFrame(columns=keys + ["color_id"] + TEXT_METRICS)
    else:
        m = with_platform_total(mentions.dropna(subset=keys))
        m["apparel_context"] = as_bool(m["apparel_context"]).astype(int)
        m["apparel_image"] = as_bool(m["post_has_apparel_image"]).astype(int)
        m["apparel_both"] = m["apparel_context"] & m["apparel_image"]
        m["engagement"] = pd.to_numeric(m["engagement"], errors="coerce").fillna(0)
        agg = (m.groupby(keys + ["color_id"])
               .agg(post_count=("post_id", "nunique"), mention_count=("mention_count", "sum"),
                    weighted_mentions=("confidence_weight", "sum"), engagement_sum=("engagement", "sum"),
                    apparel_context_posts=("apparel_context", "sum"),
                    apparel_image_posts=("apparel_image", "sum"), apparel_both_posts=("apparel_both", "sum"))
               .reset_index())
    out = zero_fill(totals, agg, colors, keys, TEXT_METRICS)
    out["share_of_posts"] = (out["post_count"] / out["posts_total"]).round(4)
    return out


def image_signal(rows: pd.DataFrame, keys: list[str], colors: pd.DataFrame) -> pd.DataFrame:
    """rows must already carry the period column named in keys."""
    rows = with_platform_total(rows.dropna(subset=keys))
    if rows.empty:
        return pd.DataFrame()
    rows["is_dominant"] = (rows["color_rank"] == 1).astype(int)
    totals = rows.groupby(keys).agg(images_total=("image_key", "nunique")).reset_index()
    agg = (rows.groupby(keys + ["color_id"])
           .agg(image_count=("image_key", "nunique"), proportion_sum=("proportion", "sum"),
                dominant_count=("is_dominant", "sum"))
           .reset_index())
    out = zero_fill(totals, agg, colors, keys, IMAGE_METRICS)
    out["share_of_pixels"] = (out["proportion_sum"] / out["images_total"]).round(4)
    out["proportion_sum"] = out["proportion_sum"].round(4)
    return out


def combine(text: pd.DataFrame, image: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    if text.empty or image.empty:
        combined = text if image.empty else image
    else:
        combined = text.merge(image, on=keys + COLOR_COLUMNS, how="outer")
    return combined.sort_values(keys + ["color_id"]).reset_index(drop=True) if not combined.empty else combined
