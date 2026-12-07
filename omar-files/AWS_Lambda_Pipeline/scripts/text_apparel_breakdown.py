"""How many text color mentions come from posts with an apparel image / apparel wording, per platform.

  any            every post mentioning the color
  apparel_image  post_has_apparel_image (CLIP apparel classifier found >= 1 apparel image in the post)
  apparel_text   apparel_context (a clothing word within 4 tokens of the color word)
  both           apparel image AND apparel wording

Usage: python scripts/text_apparel_breakdown.py --run-id full-02 [--top 10]
"""
from __future__ import annotations

import argparse

from _common import CONFIG  # noqa: F401  (sets bucket / AWS env)

import pandas as pd  # noqa: E402

from pipeline import layout, s3io  # noqa: E402


def as_bool(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower().eq("true")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()

    prefix = f"{layout.run_prefix(args.run_id)}text_colors/"
    keys = [k for k in s3io.list_keys(prefix, ".csv.gz") if k.endswith("/color_mentions.csv.gz")]
    frames = [s3io.read_csv(k, dtype={"post_id": str}) for k in keys]
    m = pd.concat([f for f in frames if not f.empty], ignore_index=True)
    m["apparel_image"] = as_bool(m["post_has_apparel_image"])
    m["apparel_text"] = as_bool(m["apparel_context"])
    m["both"] = m["apparel_image"] & m["apparel_text"]

    for platform, g in m.groupby("platform"):
        per_post = g.groupby("post_id")[["apparel_image", "apparel_text", "both"]].any()
        print(f"\n[{platform}] posts with a color mention: {len(per_post)}")
        for col in per_post.columns:
            n = int(per_post[col].sum())
            print(f"  {col:14s} {n:6d} posts ({n / len(per_post):.0%})")
        table = pd.DataFrame({
            "any": g.groupby("color_name")["post_id"].nunique(),
            "apparel_image": g[g["apparel_image"]].groupby("color_name")["post_id"].nunique(),
            "apparel_text": g[g["apparel_text"]].groupby("color_name")["post_id"].nunique(),
            "both": g[g["both"]].groupby("color_name")["post_id"].nunique(),
        }).fillna(0).astype(int).sort_values("any", ascending=False).head(args.top)
        print(table.to_string())


if __name__ == "__main__":
    main()
