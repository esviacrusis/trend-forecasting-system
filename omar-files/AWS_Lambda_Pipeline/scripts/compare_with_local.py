"""Compare a run's cloud text results with the local Step 1 outputs (read only).

For each platform x brand present in both, compares the set of (post_id, color_id) mention pairs from
results/<run_id>/text_colors/ with Social_Color_Extractions/outputs/<platform>/color_mentions/
<brand> - <platform> - color_mentions.csv. Differences are expected only where inputs differ
(e.g. Instagram brands scraped after the last local run, or a newer lexicon).

Usage: python scripts/compare_with_local.py --run-id <run_id>
"""
from __future__ import annotations

import argparse
import sys

from _common import SOCIAL_SRC

import pandas as pd  # noqa: E402

import social_sources as ss  # noqa: E402
from pipeline import layout, s3io  # noqa: E402


def local_mentions(platform: str, brand: str) -> pd.DataFrame | None:
    path = SOCIAL_SRC / "outputs" / platform / "color_mentions" / f"{brand} - {platform} - color_mentions.csv"
    if not path.exists():
        return None
    return pd.read_csv(path, dtype={"post_id": str}, usecols=["post_id", "color_id", "lexicon_version"],
                       encoding="utf-8-sig")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()

    rows = []
    for platform in layout.PLATFORMS:
        for brand in ss.list_brands(platform):
            key = layout.text_result_key(args.run_id, platform, brand, "color_mentions")
            local = local_mentions(platform, brand)
            if local is None or not s3io.exists(key):
                continue
            cloud = s3io.read_csv(key, dtype={"post_id": str}, usecols=["post_id", "color_id", "lexicon_version"])
            a = set(zip(local["post_id"], local["color_id"]))
            b = set(zip(cloud["post_id"], cloud["color_id"]))
            rows.append({
                "platform": platform, "brand": brand,
                "local_lexicon": ";".join(sorted(local["lexicon_version"].astype(str).unique())),
                "cloud_lexicon": ";".join(sorted(cloud["lexicon_version"].astype(str).unique())),
                "local_pairs": len(a), "cloud_pairs": len(b), "both": len(a & b),
                "only_local": len(a - b), "only_cloud": len(b - a),
                "match_pct": round(100 * len(a & b) / len(a | b), 2) if a | b else 100.0,
            })
    if not rows:
        print("Nothing to compare (no brand has both local and cloud results).")
        return 1
    report = pd.DataFrame(rows)
    with pd.option_context("display.width", 200, "display.max_rows", 100):
        print(report.to_string(index=False))
    print(f"\nexact match: {(report['match_pct'] == 100).sum()}/{len(report)} brands")
    return 0


if __name__ == "__main__":
    sys.exit(main())
