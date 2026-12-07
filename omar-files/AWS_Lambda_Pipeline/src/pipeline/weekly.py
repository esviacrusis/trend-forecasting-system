"""Lambda: weekly color time series from one run's text and image results (metrics: see aggregate.py).

Event: {"run_id"}
Writes results/<run_id>/weekly/{weekly_text_signal,weekly_image_signal,weekly_color_signal}.csv + summary.json
Keys: platform x brand x week_start x color. Weeks start on Monday (UTC). Undated rows (runway looks) are left
out here; they are covered by the seasonal step.
"""
from __future__ import annotations

import json

import pandas as pd

from . import aggregate, layout, s3io
from .social import canonical_colors

KEYS = ["platform", "brand", "week_start"]


def week_start(created_at: pd.Series) -> pd.Series:
    ts = pd.to_datetime(created_at, utc=True, errors="coerce").dt.tz_localize(None)
    return ts.dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")


def with_week(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.assign(week_start=week_start(frame["created_at"])) if not frame.empty else frame


def handler(event, context=None):
    run_id = event["run_id"]
    colors = canonical_colors()
    posts, mentions = aggregate.load_text(run_id)
    rows = aggregate.load_images(run_id)

    text = aggregate.text_signal(with_week(posts), with_week(mentions), KEYS, colors) if not posts.empty \
        else pd.DataFrame()
    image = aggregate.image_signal(with_week(rows), KEYS, colors) if not rows.empty else pd.DataFrame()
    combined = aggregate.combine(text, image, KEYS)

    summary = {"run_id": run_id}
    for name, frame in (("weekly_text_signal", text), ("weekly_image_signal", image),
                        ("weekly_color_signal", combined)):
        s3io.write_csv(frame, layout.weekly_key(run_id, name))
        summary[name] = {"rows": len(frame),
                         "weeks": int(frame["week_start"].nunique()) if not frame.empty else 0}
    s3io.write_bytes(layout.weekly_key(run_id, "summary").replace(".csv", ".json"),
                     json.dumps(summary, indent=2).encode(), "application/json")
    return {"status": "ok", **summary}
