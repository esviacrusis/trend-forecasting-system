"""Compare SS2025 signal-strength features by editorial outcome label."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from model_pipeline_common import load_engineered_features, prepare_features  # noqa: E402
from train_trend_model import get_connection  # noqa: E402


LABELS = ROOT / "files/ch2_part2_stage2_ss2025_editorial_labels_20261204.csv"
OUTPUT = ROOT / "files/ch2_part3_stage0_ss2025_signal_editorial_comparison_20261204.csv"
REPORT = ROOT / "files/ch2_part3_stage0_ss2025_signal_editorial_comparison_20261204.md"

SIGNALS = [
    ("runway_looks_with_color", "Runway look count"),
    ("runway_prominence_score", "Runway prominence"),
    ("instagram_weighted_engagement", "Instagram engagement"),
    ("twitter_weighted_engagement", "Twitter/X engagement"),
    ("cross_platform_coverage", "Cross-platform coverage"),
    ("avg_velocity_score", "Social velocity"),
    ("avg_persistence_score", "Social persistence"),
    ("google_trends_avg_index", "Google Trends average"),
    ("google_trends_acceleration", "Google Trends acceleration"),
    ("time_to_peak_days", "Google Trends time to peak"),
]


def main() -> None:
    labels = pd.read_csv(LABELS, dtype=str, keep_default_na=False)
    labels["editorial_label"] = labels["editorial_label"].astype(int)
    with get_connection() as conn:
        features = load_engineered_features(conn, run_id="bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7")
    frame = prepare_features(features).merge(
        labels[["feature_id", "editorial_label"]], on="feature_id", how="inner", validate="one_to_one"
    )
    if len(frame) != 80:
        raise ValueError(f"Expected 80 rows, found {len(frame)}")

    rows: list[dict[str, object]] = []
    for field, label in SIGNALS:
        for outcome, group_name in [(1, "editorial_present"), (0, "editorial_absent")]:
            values = pd.to_numeric(frame.loc[frame["editorial_label"] == outcome, field], errors="coerce")
            nonzero = values[values != 0].dropna()
            rows.append(
                {
                    "signal_field": field,
                    "signal_name": label,
                    "editorial_group": group_name,
                    "rows": int(len(values)),
                    "nonzero_or_observed_rows": int(nonzero.count()),
                    "coverage_rate": round(float(nonzero.count() / len(values)), 4) if len(values) else 0,
                    "mean_including_zero_fill": round(float(values.mean()), 6),
                    "median_including_zero_fill": round(float(values.median()), 6),
                    "mean_observed_nonzero": round(float(nonzero.mean()), 6) if not nonzero.empty else None,
                }
            )

    pd.DataFrame(rows).to_csv(OUTPUT, index=False)
    present = frame[frame["editorial_label"] == 1]
    absent = frame[frame["editorial_label"] == 0]
    report = f"""# Chapter 2 — Part 3 — Stage 0 Output

## SS2025 Signal Strength versus Editorial Outcome

**Date:** 2026-12-04  
**Status:** COMPLETE — descriptive comparison  
**Database writes:** None  
**Model training:** None

## 1. Purpose

Compare pre-forecast runway, social, and Google Trends signal fields between the five Vogue/NBS colors identified in the approved editorial articles and the 75 colors absent from those articles.

This is descriptive validation. It does not establish causality or editorial influence.

## 2. Groups

| Group | Rows |
|---|---:|
| Editorial-present | {len(present)} |
| Editorial-absent | {len(absent)} |

## 3. Signals compared

- runway look count and prominence;
- Instagram and Twitter/X engagement;
- cross-platform coverage;
- social velocity and persistence; and
- Google Trends average, acceleration, and time-to-peak.

Detailed results:

`{OUTPUT.relative_to(ROOT)}`

## 4. Interpretation rules

- The positive editorial group is small, so group comparisons are unstable.
- Higher signal values are descriptive associations, not proof of editorial causation.
- Google Trends is too sparse in the current feature run for a strong conclusion.
- Zero-filled values may represent missing signal coverage rather than true zero activity.
- Editorial outcome evidence is post-forecast; signals are pre-forecast inputs.

## 5. Boundary confirmation

- No database rows were inserted or updated.
- `engineered_features` was not modified.
- No labels were changed.
- No model was trained.
- Retail outcomes remain separate.

## 6. Next action

Proceed to **Chapter 2 → Part 3 → Stage 1 — Document editorial source coverage, mapping, and sample-size limitations**.
"""
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
