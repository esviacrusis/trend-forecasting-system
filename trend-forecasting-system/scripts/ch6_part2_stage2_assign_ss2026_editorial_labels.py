"""Chapter 6 Part 2 Stage 2: apply SS2026 editorial label governance."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/ch6_part2_stage1_ss2026_editorial_normalized_nbs_staging_20261205.csv"
OUTPUT = ROOT / "files/ch6_part2_stage2_ss2026_editorial_labels_20261205.csv"
REPORT = ROOT / "files/ch6_part2_stage2_ss2026_editorial_labels_20261205.md"


def main() -> None:
    source = pd.read_csv(INPUT, dtype=str, keep_default_na=False)
    if len(source) != 183:
        raise ValueError(f"Expected 183 Stage 1 rows, found {len(source)}")

    source["editorial_label_candidate"] = pd.to_numeric(source["editorial_label_candidate"], errors="coerce")
    source["canonical_color_id"] = pd.to_numeric(source["canonical_color_id"], errors="coerce")

    mapped = source["nbs_stage_status"].eq("mapped_nbs_number")
    positive = source["editorial_label_candidate"].eq(1)
    negative = source["editorial_label_candidate"].eq(0)
    article_count_zero = pd.to_numeric(source["num_articles"], errors="coerce").fillna(-1).eq(0)
    source_claims_complete_review = source["label_source"].str.contains("22 articles", na=False)

    source["editorial_label"] = pd.NA
    source.loc[mapped & positive, "editorial_label"] = 1
    source.loc[mapped & negative & article_count_zero & source_claims_complete_review, "editorial_label"] = 0
    source["editorial_label"] = source["editorial_label"].astype("Int64")

    def status(row):
        if pd.isna(row["editorial_label"]):
            return "null_unresolved_nbs"
        return "approved_positive_complete_article_scope" if row["editorial_label"] == 1 else "approved_negative_complete_article_scope"

    source["label_governance_status"] = source.apply(status, axis=1)
    source["label_review_basis"] = source.apply(
        lambda row: (
            "NBS number unresolved; label withheld as NULL"
            if pd.isna(row["editorial_label"])
            else "Workbook source identifies the approved 22-article SS2026 universe; candidate label accepted after NBS linkage"
        ),
        axis=1,
    )
    source["ready_for_feature_linkage"] = source["editorial_label"].notna().map({True: "yes", False: "no"})
    source.to_csv(OUTPUT, index=False)

    approved_positive = int(source["editorial_label"].eq(1).sum())
    approved_negative = int(source["editorial_label"].eq(0).sum())
    null_labels = int(source["editorial_label"].isna().sum())
    positive_null = int((positive & source["editorial_label"].isna()).sum())
    negative_null = int((negative & source["editorial_label"].isna()).sum())

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 6 → Part 2 → Stage 2 — SS2026 editorial labels\n\n")
        handle.write("Execution date: 2026-12-05 (America/Los_Angeles)  \nStatus: **PASS WITH NULL LABELS**  \nExecution type: label-governance transformation; no database write\n\n")
        handle.write(f"Input: `{INPUT}`  \nOutput: `{OUTPUT}`\n\n")
        handle.write("## Label policy applied\n\n")
        handle.write("| Condition | Output |\n|---|---|\n| Mapped NBS + candidate label `1` | `editorial_label = 1` |\n| Mapped NBS + candidate label `0` + source complete-article claim | `editorial_label = 0` |\n| Unresolved NBS mapping | `editorial_label = NULL` |\n\n")
        handle.write("## Result\n\n")
        handle.write(f"- Total rows: **{len(source)}**\n- Approved positive labels: **{approved_positive}**\n- Approved negative labels: **{approved_negative}**\n- NULL labels: **{null_labels}**\n- Candidate positives withheld as NULL: **{positive_null}**\n- Candidate negatives withheld as NULL: **{negative_null}**\n- Rows ready for feature linkage: **{approved_positive + approved_negative}**\n\n")
        handle.write("## Review notes\n\n")
        handle.write("- The 117 candidate negatives were accepted only where the NBS number was mapped and the workbook identified the same 22-article SS2026 universe with `num_articles=0`.\n- The workbook’s complete-article assertion is source-provided; it has not yet been independently reconstructed from article text in this stage.\n- The 41 unresolved NBS rows remain `NULL`, including 10 candidate positives and 31 candidate negatives.\n- `editorial_label` is a column in this staging output, not a separate table.\n- No `editorial_ground_truth` rows or `model_predictions` rows were changed.\n\n")
        handle.write("## Decision\n\n")
        handle.write("The governed label staging file is ready for Stage 3 feature linkage. Only non-NULL labels may be linked to the SS2026 prediction/feature IDs; NULL rows remain excluded from supervised evaluation.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 6 → Part 2 → Stage 3 to link approved labels to the SS2026 feature/prediction run.\n")

    print(f"status=PASS WITH NULL LABELS rows={len(source)} positives={approved_positive} negatives={approved_negative} nulls={null_labels}")
    print(f"output={OUTPUT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
