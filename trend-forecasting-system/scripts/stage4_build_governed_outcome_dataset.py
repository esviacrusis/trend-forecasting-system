"""Stage 4: build the governed outcome-training handoff."""

from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage3output_outcome_validation_dataset_20261202.csv"
OUTPUT = ROOT / "files/stage4output_governed_outcome_training_dataset_20261202.csv"
REPORT = ROOT / "files/stage4output_governed_outcome_training_dataset_20261202.md"
POLICY_VERSION = "positive_only_for_validation_v1_20261202"


def main() -> None:
    df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)
    if len(df) != 80:
        raise ValueError("Expected the frozen 80-row Stage 3 dataset.")

    editorial_present = df["editorial_label"].ne("")
    retail_present = df["retail_adoption_label"].ne("")
    governed = df[editorial_present | retail_present].copy()
    governed["editorial_training_eligible"] = editorial_present[governed.index].astype(int)
    governed["retail_training_eligible"] = retail_present[governed.index].astype(int)
    governed["label_policy_version"] = POLICY_VERSION
    governed["training_row_status"] = governed.apply(
        lambda row: "eligible_for_both_targets"
        if row["editorial_training_eligible"] == 1 and row["retail_training_eligible"] == 1
        else "eligible_for_editorial_target"
        if row["editorial_training_eligible"] == 1
        else "eligible_for_retail_target",
        axis=1,
    )

    keep = [
        "feature_id", "color_id", "season", "year", "run_id", "feature_window_start", "feature_window_end",
        "editorial_label", "editorial_label_source", "editorial_label_method", "editorial_annotated_at",
        "retail_adoption_label", "retail_label_status", "retail_adoption_score", "retail_observation_count",
        "retail_product_count", "retail_retailer_count", "retail_source_color_term_count",
        "editorial_outcome_window_start", "editorial_outcome_window_end", "retail_outcome_window_start",
        "retail_outcome_window_end", "outcome_coverage_status", "editorial_training_eligible",
        "retail_training_eligible", "label_policy_version", "training_row_status",
    ]
    governed[keep].to_csv(OUTPUT, index=False)

    editorial_rows = int(editorial_present.sum())
    retail_rows = int(retail_present.sum())
    both_rows = int((editorial_present & retail_present).sum())
    neither_rows = int((~editorial_present & ~retail_present).sum())
    report = f"""# Stage 4 Governed Outcome-Training Dataset

**Execution date:** 2026-12-02  
**Status:** Complete; governed training handoff prepared  
**Label policy:** `{POLICY_VERSION}`

## Purpose

Create the controlled Y-side handoff from the frozen 80-row outcome-validation dataset. Editorial and retail outcomes remain separate targets. Only rows with approved positive evidence are included in this training handoff; rows with no outcome remain excluded rather than being assigned `0`.

## Result

| Measure | Rows |
|---|---:|
| Frozen feature rows reviewed | 80 |
| Governed rows with at least one approved outcome | {len(governed)} |
| Editorial target-eligible rows | {editorial_rows} |
| Retail target-eligible rows | {retail_rows} |
| Rows eligible for both targets | {both_rows} |
| Rows excluded for missing outcomes | {neither_rows} |
| Negative labels created | 0 |

## Target fields

The output preserves separate target fields:

```text
editorial_label
retail_adoption_label
```

The model-training code must select one target explicitly. It must not treat the two columns as a combined target and must not use outcome columns as predictors.

## Training eligibility

- Editorial-only training may use the 5 rows where `editorial_training_eligible = 1`.
- Retail-only training may use the 40 rows where `retail_training_eligible = 1`.
- Four rows are eligible for both separate target views.
- The 39 rows with neither outcome are excluded from supervised training but remain represented in the Stage 3 coverage dataset.

## Limitations

- All approved labels are positive; no negative labels are available.
- Editorial training has only 5 labeled rows and is not sufficient for a reliable production model.
- Retail training has 40 provisional presence labels and no approved negatives.
- Retail product counts and adoption scores remain incomplete.
- This handoff supports controlled research evaluation, not a final production target.

## Boundary confirmation

- `engineered_features` was not modified.
- No database writes were performed.
- No combined `validated_high_impact_label` was created.
- The proxy baseline remains unchanged.

Next stage: Stage 5 — choose the first supervised target.
"""
    REPORT.write_text(report, encoding="utf-8")
    print(f"WROTE {OUTPUT}")
    print(f"WROTE {REPORT}")
    print(f"SUMMARY governed={len(governed)} editorial={editorial_rows} retail={retail_rows} both={both_rows} neither={neither_rows}")


if __name__ == "__main__":
    main()
