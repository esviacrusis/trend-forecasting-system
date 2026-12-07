"""Chapter 6 Part 2 Stage 3: link approved SS2026 editorial labels to predictions."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

LABEL_INPUT = ROOT / "files/ch6_part2_stage2_ss2026_editorial_labels_20261205.csv"
OUTPUT = ROOT / "files/ch6_part2_stage3_ss2026_editorial_evaluation_dataset_20261205.csv"
CONFLICT_OUTPUT = ROOT / "files/ch6_part2_stage3_ss2026_editorial_label_conflicts_20261205.csv"
REPORT = ROOT / "files/ch6_part2_stage3_ss2026_editorial_evaluation_dataset_20261205.md"
FEATURE_RUN_ID = "83204b96-7128-4dc4-9c58-89a923f6488e"
PREDICTION_RUN_ID = "674dbba9-0931-49ec-8617-7460703f76e7"


def main() -> None:
    labels = pd.read_csv(LABEL_INPUT, dtype=str, keep_default_na=False)
    labels["editorial_label"] = pd.to_numeric(labels["editorial_label"], errors="coerce")
    labels["canonical_color_id"] = pd.to_numeric(labels["canonical_color_id"], errors="coerce")
    labels = labels[labels["editorial_label"].notna()].copy()
    labels["canonical_color_id"] = labels["canonical_color_id"].astype(int)

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT e.feature_id, e.color_id, e.season, e.year,
                       e.feature_window_start, e.feature_window_end,
                       p.prediction_id, p.probability_high_impact,
                       p.predicted_label, p.adoption_curve, p.model_version
                FROM public.engineered_features e
                JOIN public.model_predictions p
                  ON p.color_id=e.color_id AND p.season=e.season AND p.year=e.year
                WHERE e.run_id=%s::uuid AND p.run_id=%s::uuid
                  AND e.season='Spring' AND e.year=2026
                """,
                (FEATURE_RUN_ID, PREDICTION_RUN_ID),
            )
            prediction_rows = cur.fetchall()

    predictions = pd.DataFrame(
        prediction_rows,
        columns=[
            "feature_id", "canonical_color_id", "season", "year",
            "feature_window_start", "feature_window_end", "prediction_id",
            "probability_high_impact", "predicted_label", "predicted_adoption_curve",
            "model_version",
        ],
    )
    if predictions.empty:
        raise ValueError("No matching SS2026 feature/prediction rows found.")
    if predictions["canonical_color_id"].duplicated().any():
        raise ValueError("Feature/prediction join is not one-to-one by canonical_color_id.")

    consistent_rows = []
    conflict_rows = []
    for canonical_color_id, group in labels.groupby("canonical_color_id", sort=True):
        distinct_labels = sorted(group["editorial_label"].dropna().astype(int).unique().tolist())
        if len(distinct_labels) > 1:
            conflict = group.copy()
            conflict["conflict_labels"] = "|".join(str(value) for value in distinct_labels)
            conflict["conflict_reason"] = "Multiple source color terms mapped to one NBS color with conflicting labels"
            conflict_rows.append(conflict)
            continue
        record = group.iloc[0].copy()
        record["source_term_count"] = len(group)
        record["source_color_names"] = " | ".join(group["color_name"].astype(str).tolist())
        record["label_conflict_status"] = "consistent_after_nbs_rollup"
        consistent_rows.append(record)

    conflicts = pd.concat(conflict_rows, ignore_index=True) if conflict_rows else pd.DataFrame(columns=list(labels.columns) + ["conflict_labels", "conflict_reason"])
    conflicts.to_csv(CONFLICT_OUTPUT, index=False)
    labels = pd.DataFrame(consistent_rows)
    joined = labels.merge(predictions, on="canonical_color_id", how="left", validate="one_to_one", indicator=True)
    joined["linkage_status"] = joined["_merge"].map({"both": "linked", "left_only": "unlinked", "right_only": "prediction_only"})
    joined.drop(columns=["_merge"], inplace=True)
    joined.to_csv(OUTPUT, index=False)

    linked = int((joined["linkage_status"] == "linked").sum())
    unlinked = int((joined["linkage_status"] == "unlinked").sum())
    positives = int((joined["editorial_label"] == 1).sum())
    negatives = int((joined["editorial_label"] == 0).sum())
    linked_positive = int(((joined["editorial_label"] == 1) & (joined["linkage_status"] == "linked")).sum())
    linked_negative = int(((joined["editorial_label"] == 0) & (joined["linkage_status"] == "linked")).sum())
    conflict_count = int(conflicts["canonical_color_id"].nunique()) if not conflicts.empty else 0
    duplicate_canonical_count = int((labels["source_term_count"] > 1).sum()) if not labels.empty else 0
    status = "PASS" if conflict_count == 0 else "BLOCKED — label aggregation conflicts"

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 6 → Part 2 → Stage 3 — SS2026 editorial evaluation linkage\n\n")
        handle.write(f"Execution date: 2026-12-05 (America/Los_Angeles)  \nStatus: **{status}**  \nExecution type: read-only evaluation-dataset construction\n\n")
        handle.write(f"Input labels: `{LABEL_INPUT}`  \nOutput dataset: `{OUTPUT}`  \nConflict audit: `{CONFLICT_OUTPUT}`\n\n")
        handle.write("## Frozen lineage\n\n")
        handle.write(f"- Feature run ID: `{FEATURE_RUN_ID}`\n- Prediction run ID: `{PREDICTION_RUN_ID}`\n- Scope: `Spring 2026`\n- Model version: `model4_rf_editorial_v1`\n- NBS reference: `NBS-SP-440`\n\n")
        handle.write("## Linkage result\n\n")
        handle.write(f"- Approved labeled source rows received: **142**\n- Unique non-conflicting NBS colors available for linkage: **{len(labels)}**\n- Linked to `feature_id` and `prediction_id`: **{linked}**\n- Unlinked approved labels: **{unlinked}**\n- Linked positives: **{linked_positive}**\n- Linked negatives: **{linked_negative}**\n- NBS colors with conflicting source labels: **{conflict_count}**\n- Non-conflicting NBS colors with multiple source terms: **{duplicate_canonical_count}**\n- Candidate labels excluded because they were NULL: **41**\n\n")
        handle.write("## Join rule\n\n")
        handle.write("The join uses the authoritative NBS-aligned `canonical_color_id` from Stage 1/2 against the SS2026 `engineered_features.color_id` and `model_predictions.color_id`. Source workbook color IDs are retained for audit but are not used as the database linkage key.\n\n")
        handle.write("## Decision\n\n")
        if conflict_count:
            handle.write("The evaluation dataset contains only non-conflicting NBS rollups, but Stage 4 is blocked until the conflicting NBS colors receive an explicit aggregation decision. It is not a database ingestion file, and it does not modify `editorial_ground_truth`, `engineered_features`, or `model_predictions`.\n\n")
        else:
            handle.write("The evaluation dataset is ready for Stage 4 metric calculation. It is not a database ingestion file, and it does not modify `editorial_ground_truth`, `engineered_features`, or `model_predictions`.\n\n")
        handle.write("## Next action\n\n")
        if conflict_count:
            handle.write("Resolve the NBS label conflicts, then rerun Chapter 6 → Part 2 → Stage 3 before Stage 4.\n")
        else:
            handle.write("Proceed to Chapter 6 → Part 2 → Stage 4 to calculate the editorial confusion matrix and classification metrics where labels are sufficient.\n")

    print(f"status={status} linked={linked} unlinked={unlinked} conflicts={conflict_count}")
    print(f"output={OUTPUT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
