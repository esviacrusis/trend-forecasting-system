"""Compare SS2025 signal-strength features by retail adoption label."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from model_pipeline_common import load_engineered_features, prepare_features  # noqa: E402
from train_trend_model import get_connection  # noqa: E402


LABELS = ROOT / "files/ch1_part2_stage1_ss2025_retail_target_validated_20261204.csv"
OUTPUT = ROOT / "files/ch1_part3_stage0_ss2025_signal_adoption_comparison_20261204.csv"
REPORT = ROOT / "files/ch1_part3_stage0_ss2025_signal_adoption_comparison_20261204.md"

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
    labels["retail_adoption_label"] = labels["retail_adoption_label"].astype(int)
    with get_connection() as conn:
        features = load_engineered_features(conn, run_id="bcd5e0bb-3ef3-4c58-a2b7-59071c4cd0b7")
    frame = prepare_features(features).merge(
        labels[["feature_id", "retail_adoption_label"]], on="feature_id", how="inner", validate="one_to_one"
    )
    if len(frame) != 80:
        raise ValueError(f"Expected 80 rows, found {len(frame)}")

    rows: list[dict[str, object]] = []
    for field, label in SIGNALS:
        for adoption, group_name in [(1, "retail_present"), (0, "retail_absent")]:
            values = pd.to_numeric(frame.loc[frame["retail_adoption_label"] == adoption, field], errors="coerce")
            nonzero = values[values != 0].dropna()
            rows.append(
                {
                    "signal_field": field,
                    "signal_name": label,
                    "retail_group": group_name,
                    "rows": int(len(values)),
                    "nonzero_or_observed_rows": int(nonzero.count()),
                    "coverage_rate": round(float(nonzero.count() / len(values)), 4),
                    "mean_including_zero_fill": round(float(values.mean()), 6),
                    "median_including_zero_fill": round(float(values.median()), 6),
                    "mean_observed_nonzero": round(float(nonzero.mean()), 6) if not nonzero.empty else None,
                }
            )

    output = pd.DataFrame(rows)
    output.to_csv(OUTPUT, index=False)

    adopted = frame[frame["retail_adoption_label"] == 1]
    absent = frame[frame["retail_adoption_label"] == 0]
    report = f"""# Chapter 1 — Part 3 — Stage 0 Output

## SS2025 Signal Strength versus Retail Adoption

**Date:** 2026-12-04  
**Status:** COMPLETE — descriptive comparison  
**Database writes:** None  
**Model training:** None

## 1. Purpose

Compare pre-forecast runway, social, and Google Trends signal fields between the 40 Vogue/NBS colors observed in retail and the 40 colors classified as absent from the approved retail universe.

This is descriptive validation. It does not establish causality or commercial demand strength.

## 2. Groups

| Group | Rows |
|---|---:|
| Retail present | {len(adopted)} |
| Retail absent | {len(absent)} |

## 3. Signal fields compared

- runway look count and runway prominence;
- Instagram and Twitter/X engagement;
- cross-platform coverage;
- social velocity and persistence;
- Google Trends average index and acceleration; and
- time to Google Trends peak.

The detailed comparison is in:

`{OUTPUT.relative_to(ROOT)}`

## 4. Interpretation rules

- Higher signal values among retail-present colors are descriptive associations only.
- Google Trends coverage must be interpreted separately because the SS2025 feature run contains sparse Trends observations.
- Zero-filled values may represent missing signal coverage rather than true zero activity.
- Retail presence is the outcome; signal fields are pre-forecast predictors.

## 5. Boundary confirmation

- No database rows were inserted or updated.
- `engineered_features` was not modified.
- No model was trained.
- No target labels were changed.
- No combined editorial/retail target was created.

## 6. Next action

Proceed to **Chapter 1 → Part 3 → Stage 1 — Document source coverage and limitations**.
"""
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
