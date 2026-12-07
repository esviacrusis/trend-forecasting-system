"""Lambda: season-level color signals from one run's text and image results (metrics: see aggregate.py).

Event: {"run_id"}
Writes results/<run_id>/seasonal/{season_text_signal,season_image_signal,season_color_signal}.csv + summary.json
Keys: platform x brand x season_window x color. Covers every platform, including the undated vogue runway looks
(Spring 2024 -> SS2024, Spring 2025 -> SS2025, Fall 2025 -> FW2025), so runway and social colors line up by season.
"""
from __future__ import annotations

import json

from . import aggregate, layout, s3io
from .social import canonical_colors

KEYS = ["platform", "brand", "season_window"]


def handler(event, context=None):
    run_id = event["run_id"]
    colors = canonical_colors()
    posts, mentions = aggregate.load_text(run_id)
    rows = aggregate.load_images(run_id)

    text = aggregate.text_signal(posts, mentions, KEYS, colors) if not posts.empty else posts
    image = aggregate.image_signal(rows, KEYS, colors) if not rows.empty else rows
    combined = aggregate.combine(text, image, KEYS)

    summary = {"run_id": run_id}
    for name, frame in (("season_text_signal", text), ("season_image_signal", image),
                        ("season_color_signal", combined)):
        s3io.write_csv(frame, layout.seasonal_key(run_id, name))
        groups = (frame.groupby(["platform", "season_window"]).size().index.map("/".join).tolist()
                  if not frame.empty else [])
        summary[name] = {"rows": len(frame), "platform_seasons": groups}
    s3io.write_bytes(layout.seasonal_key(run_id, "summary").replace(".csv", ".json"),
                     json.dumps(summary, indent=2).encode(), "application/json")
    return {"status": "ok", **summary}
