"""Quick look at a run's results: top colors per platform from text mentions and from image palettes.

Usage: python scripts/peek_results.py --run-id <run_id> [--top 10]
"""
from __future__ import annotations

import argparse

from _common import CONFIG  # noqa: F401  (sets bucket / AWS env)

from pipeline import layout, s3io  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()

    text = s3io.read_csv(layout.weekly_key(args.run_id, "weekly_text_signal"))
    image = s3io.read_csv(layout.weekly_key(args.run_id, "weekly_image_signal"))
    for platform in layout.PLATFORMS:
        t = text[(text["platform"] == platform) & (text["brand"] == "ALL")]
        posts = t.drop_duplicates("week_start")["posts_total"].sum()
        top_t = t.groupby("color_name")["post_count"].sum().nlargest(args.top)
        print(f"\n[{platform}] text: {posts} posts | top colors by posts mentioning:")
        print("  " + ", ".join(f"{c} {int(v)}" for c, v in top_t.items()))

        i = image[(image["platform"] == platform) & (image["brand"] == "ALL")]
        if i.empty:
            continue
        images = i.drop_duplicates("week_start")["images_total"].sum()
        share = (i.groupby("color_name")["proportion_sum"].sum() / images).nlargest(args.top)
        dom = i.groupby("color_name")["dominant_count"].sum().nlargest(args.top)
        print(f"[{platform}] images: {images} | top colors by pixel share:")
        print("  " + ", ".join(f"{c} {v:.1%}" for c, v in share.items()))
        print("  dominant (rank-1) color counts: " + ", ".join(f"{c} {int(v)}" for c, v in dom.items()))


if __name__ == "__main__":
    main()
