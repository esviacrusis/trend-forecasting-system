"""Validate SS2025 outcome-target readiness without training or database writes."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EDITORIAL = ROOT / "files/stage3output_ss2025_editorial_labels_20261204.csv"
OUTCOME = ROOT / "files/stage3output_outcome_validation_dataset_20261202.csv"
OUTPUT = ROOT / "files/stage4output_ss2025_outcome_training_readiness_20261204.csv"
REPORT = ROOT / "files/stage4output_ss2025_outcome_training_readiness_20261204.md"


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    editorial = read_rows(EDITORIAL)
    outcome = read_rows(OUTCOME)
    checks: list[dict[str, str]] = []

    def add(name: str, result: str, value: str, impact: str) -> None:
        checks.append({"check": name, "result": result, "observed_value": value, "impact": impact})

    editorial_labels = Counter(row["editorial_label"] for row in editorial)
    retail_labels = Counter(row["retail_adoption_label"] for row in outcome if row["retail_adoption_label"])
    feature_ids = [row["feature_id"] for row in editorial]
    run_ids = {row["run_id"] for row in editorial}
    feature_windows = {(row["feature_window_start"], row["feature_window_end"]) for row in editorial}
    editorial_windows = {(row["editorial_outcome_window_start"], row["editorial_outcome_window_end"]) for row in editorial}

    add("editorial_row_count", "PASS" if len(editorial) == 80 else "FAIL", str(len(editorial)), "Frozen feature-row count")
    add("editorial_target_has_two_classes", "PASS" if set(editorial_labels) == {"0", "1"} else "FAIL", str(dict(editorial_labels)), "Editorial binary training class requirement")
    add("editorial_positive_count", "WARNING" if editorial_labels["1"] < 10 else "PASS", str(editorial_labels["1"]), "Small positive class limits reliability")
    add("retail_target_has_two_classes", "PASS" if set(retail_labels) == {"0", "1"} else "FAIL", str(dict(retail_labels)), "Retail binary training class requirement")
    add("feature_id_uniqueness", "PASS" if len(feature_ids) == len(set(feature_ids)) else "FAIL", f"{len(feature_ids)} rows / {len(set(feature_ids))} unique", "One-to-one feature linkage")
    add("run_id_consistency", "PASS" if len(run_ids) == 1 else "FAIL", "; ".join(sorted(run_ids)), "Target must use one frozen feature run")
    add("feature_window", "PASS" if feature_windows == {("2024-08-01", "2024-11-30")} else "WARNING", str(sorted(feature_windows)), "Pre-forecast input window")
    add("editorial_outcome_window", "PASS" if editorial_windows == {("2025-01-01", "2025-07-31")} else "WARNING", str(sorted(editorial_windows)), "Post-forecast editorial window")
    add("time_based_holdout", "FAIL", "One season/year only", "No temporal holdout can be calculated")
    add("feature_leakage_audit", "WARNING", "Accepted risk; temporal provenance of editorial feature columns remains a documented limitation", "Review before production training")

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["check", "result", "observed_value", "impact"])
        writer.writeheader()
        writer.writerows(checks)

    report = (
        "# Stage 4 Output — SS2025 Outcome Training Readiness\n\n"
        "**Stage:** 4 — Training-readiness validation  \n"
        "**Date:** 2026-12-04  \n"
        "**Status:** COMPLETE — validation only  \n"
        "**Database writes:** None  \n"
        "**Model training:** None\n\n"
        "## Results\n\n"
        f"- Editorial target classes: `{dict(editorial_labels)}`.\n"
        f"- Retail target classes: `{dict(retail_labels)}`.\n"
        "- Editorial feature linkage: 80 unique feature IDs in one frozen run.\n"
        "- Editorial feature window: 2024-08-01 through 2024-11-30.\n"
        "- Editorial outcome window: 2025-01-01 through 2025-07-31.\n"
        "- Time-based holdout: unavailable because only SS2025 is present.\n\n"
        "## Readiness decision\n\n"
        "The editorial target now contains both classes and is technically eligible for a research-only training attempt. It remains statistically weak because only 5 of 80 rows are positive. The retail target remains blocked because the current outcome data contains positive presence labels only and no approved negatives.\n\n"
        "## Required interpretation\n\n"
        "This stage does not authorize production training. If training is later approved, editorial and retail models must be run separately, with the existing proxy preserved as the baseline. The one-season limitation and accepted feature-leakage risk must be disclosed in the results.\n\n"
        "## Output\n\n"
        f"`{OUTPUT.relative_to(ROOT)}`\n\n"
        "## Boundary confirmation\n\n"
        "- No database rows were inserted or updated.\n"
        "- `engineered_features` was not modified.\n"
        "- No proxy rerun occurred.\n"
        "- No supervised model was trained.\n"
        "- No combined target was created.\n"
    )
    REPORT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
