"""Regression check (reads S3, writes nothing): the shared aggregate module must reproduce a run's existing
weekly outputs on the original columns, and produce a season table.

Usage: .venv-aws/Scripts/python.exe tests/check_aggregate.py --run-id full-02
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from _common import CONFIG  # noqa: E402,F401

import pandas as pd  # noqa: E402

from pipeline import aggregate, layout, s3io, seasonal, weekly  # noqa: E402
from pipeline.social import canonical_colors  # noqa: E402


def compare(new: pd.DataFrame, old: pd.DataFrame, keys: list[str], name: str) -> None:
    cols = [c for c in old.columns if c in new.columns]
    a = new[cols].sort_values(keys + ["color_id"]).reset_index(drop=True)
    b = old[cols].sort_values(keys + ["color_id"]).reset_index(drop=True)
    for c in cols:
        if pd.api.types.is_numeric_dtype(b[c]):
            a[c] = pd.to_numeric(a[c]).astype(float).round(4)
            b[c] = b[c].astype(float).round(4)
        else:
            a[c], b[c] = a[c].astype(str), b[c].astype(str)
    pd.testing.assert_frame_equal(a, b, check_dtype=False)
    print(f"[ok] {name}: {len(a)} rows identical on {len(cols)} columns; new columns: "
          f"{sorted(set(new.columns) - set(old.columns)) or 'none'}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    colors = canonical_colors()
    posts, mentions = aggregate.load_text(args.run_id)
    rows = aggregate.load_images(args.run_id)

    text = aggregate.text_signal(weekly.with_week(posts), weekly.with_week(mentions), weekly.KEYS, colors)
    image = aggregate.image_signal(weekly.with_week(rows), weekly.KEYS, colors)
    compare(text, s3io.read_csv(layout.weekly_key(args.run_id, "weekly_text_signal")), weekly.KEYS, "weekly text")
    compare(image, s3io.read_csv(layout.weekly_key(args.run_id, "weekly_image_signal")), weekly.KEYS,
            "weekly image")

    season = aggregate.image_signal(rows, seasonal.KEYS, colors)
    totals = season[season["brand"] == "ALL"].drop_duplicates(["platform", "season_window"])
    print("[ok] season image totals:\n" + totals[["platform", "season_window", "images_total"]].to_string(index=False))


if __name__ == "__main__":
    main()
