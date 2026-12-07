"""Lambda: Step 1 social color extraction (post text + hashtags) for one platform x brand.

Event: {"run_id", "platform", "brand", "seasons": ["SS2025", "SS2026"]}
Reads  inputs/posts/<platform>/<brand>.csv.gz (written by scripts/upload_inputs.py from social_sources.load_posts)
Writes results/<run_id>/text_colors/<platform>/<brand>/{color_mentions,posts_color_summary,color_term_review}.csv.gz

Matching uses the unchanged local modules (color_text_matcher.ColorMatcher, extract_social_colors.extract).
"""
from __future__ import annotations

import pandas as pd

from . import layout, s3io
from .social import matcher

DEFAULT_SEASONS = ("SS2025", "SS2026")
NUMERIC_COLUMNS = ["follower_count", "like_count", "comment_count", "share_count", "view_count", "engagement",
                   "n_apparel_images"]
BOOL_COLUMNS = ["is_own_post", "likes_hidden", "post_has_apparel_image"]
BOOL_VALUES = {"true": True, "false": False}


def read_posts(platform: str, brand: str) -> pd.DataFrame:
    df = s3io.read_csv(layout.posts_key(platform, brand), dtype=str, keep_default_na=False)
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in BOOL_COLUMNS:
        df[col] = df[col].str.strip().str.lower().map(BOOL_VALUES).astype("object")
        df[col] = df[col].where(df[col].notna(), pd.NA)
    df["hashtags"] = df["hashtags"].map(lambda s: [t for t in s.split(";") if t])
    return df


def handler(event, context=None):
    from extract_social_colors import extract, review_table

    run_id, platform, brand = event["run_id"], event["platform"], event["brand"]
    seasons = event.get("seasons") or list(DEFAULT_SEASONS)

    posts = read_posts(platform, brand)
    posts = posts[posts["season_window"].isin(seasons)].reset_index(drop=True)
    m = matcher()
    mentions, post_summary, reviews = extract(posts, m, run_id)

    for name, frame in (("color_mentions", mentions), ("posts_color_summary", post_summary),
                        ("color_term_review", review_table(reviews))):
        s3io.write_csv(frame, layout.text_result_key(run_id, platform, brand, name))

    return {
        "status": "ok", "platform": platform, "brand": brand, "lexicon_version": m.version,
        "posts": len(posts), "posts_with_mention": int(mentions["post_id"].nunique()),
        "mention_rows": len(mentions),
    }
