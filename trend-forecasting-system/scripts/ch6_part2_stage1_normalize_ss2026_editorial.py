"""Chapter 6 Part 2 Stage 1: normalize and NBS-align SS2026 editorial evidence."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import psycopg2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config

INPUT = Path("/Users/eric/Downloads/editorial_ground_truth_ingest_till_2026_pantone_nbs_mapped.xlsx")
OUTPUT = ROOT / "files/ch6_part2_stage1_ss2026_editorial_normalized_nbs_staging_20261205.csv"
REPORT = ROOT / "files/ch6_part2_stage1_ss2026_editorial_normalized_nbs_staging_20261205.md"


def clean_int(value):
    if pd.isna(value) or value == "":
        return None
    return int(float(value))


def main() -> None:
    if not INPUT.exists():
        raise FileNotFoundError(INPUT)

    source = pd.read_excel(INPUT, sheet_name="Mapped Editorial Colors")
    source = source[(source["season"].astype(str).str.upper() == "SS") & (source["year"] == 2026)].copy()
    if source.empty:
        raise ValueError("No SS2026 rows found in the supplied workbook.")

    source["source_nbs_number"] = source["nbs_number"].apply(clean_int)

    with psycopg2.connect(**Config.from_env().db_connection_params(), connect_timeout=15) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT iscc_nbs_number, color_id, canonical_name,
                       iscc_nbs_level1, iscc_nbs_level2, iscc_nbs_level3,
                       nbs_mapping_status, nbs_reference_version, nbs_mapping_version
                FROM public.color_canonical
                WHERE iscc_nbs_number IS NOT NULL
                """
            )
            mapping_rows = cur.fetchall()

    mapping = {
        row[0]: {
            "canonical_color_id": row[1],
            "canonical_name": row[2],
            "canonical_nbs_level1": row[3],
            "canonical_nbs_level2": row[4],
            "canonical_nbs_level3": row[5],
            "canonical_mapping_status": row[6],
            "nbs_reference_version": row[7],
            "nbs_mapping_version": row[8],
        }
        for row in mapping_rows
    }

    records = []
    for _, row in source.iterrows():
        nbs_number = row["source_nbs_number"]
        canonical = mapping.get(nbs_number, {}) if nbs_number is not None else {}
        label = clean_int(row["editorial_label"])
        has_article_reference = bool(str(row.get("article_urls", "")).strip() not in ("", "nan"))
        mapping_status = "mapped_nbs_number" if canonical else "unresolved_nbs_number"
        evidence_status = "article_reference_present" if has_article_reference else "article_reference_absent"
        records.append(
            {
                "source_workbook": INPUT.name,
                "source_sheet": "Mapped Editorial Colors",
                "source_color_id": clean_int(row["color_id"]),
                "color_name": row.get("color_name"),
                "season": "Spring",
                "year": 2026,
                "season_label": "SS2026",
                "editorial_label_candidate": label,
                "num_articles": clean_int(row.get("num_articles")),
                "num_magazines": clean_int(row.get("num_magazines")),
                "confidence_tier": row.get("confidence_tier"),
                "supporting_magazines": row.get("supporting_magazines"),
                "article_dates": row.get("article_dates"),
                "article_urls": row.get("article_urls"),
                "raw_terms": row.get("raw_terms"),
                "label_source": row.get("label_source"),
                "label_method": row.get("label_method"),
                "iscc_level3_source": row.get("iscc_level3"),
                "iscc_level2_source": row.get("iscc_level2"),
                "iscc_level1_source": row.get("iscc_level1"),
                "pantone_equivalent": row.get("pantone_equivalent"),
                "pantone_reference": row.get("pantone_reference"),
                "pantone_reference_url": row.get("pantone_reference_url"),
                "pantone_mapping_status": row.get("pantone_mapping_status"),
                "source_nbs_number": nbs_number,
                "source_nbs_name": row.get("nbs_name"),
                "source_nbs_hex": row.get("nbs_hex"),
                "source_nbs_level1": row.get("nbs_level1"),
                "source_nbs_mapping_method": row.get("nbs_mapping_method"),
                "canonical_color_id": canonical.get("canonical_color_id"),
                "canonical_name": canonical.get("canonical_name"),
                "canonical_nbs_number": nbs_number if canonical else None,
                "canonical_nbs_level1": canonical.get("canonical_nbs_level1"),
                "canonical_nbs_level2": canonical.get("canonical_nbs_level2"),
                "canonical_nbs_level3": canonical.get("canonical_nbs_level3"),
                "canonical_mapping_status": canonical.get("canonical_mapping_status"),
                "nbs_reference_version": canonical.get("nbs_reference_version"),
                "nbs_mapping_version": canonical.get("nbs_mapping_version"),
                "nbs_stage_status": mapping_status,
                "article_evidence_status": evidence_status,
                "label_status": "candidate_only",
                "requires_complete_article_review": "yes" if label == 0 else "no",
            }
        )

    output = pd.DataFrame(records)
    output.to_csv(OUTPUT, index=False)

    mapped = int((output["nbs_stage_status"] == "mapped_nbs_number").sum())
    unresolved = int((output["nbs_stage_status"] == "unresolved_nbs_number").sum())
    positive = int((output["editorial_label_candidate"] == 1).sum())
    negative = int((output["editorial_label_candidate"] == 0).sum())
    positive_unresolved = int(((output["editorial_label_candidate"] == 1) & (output["nbs_stage_status"] == "unresolved_nbs_number")).sum())
    negative_unresolved = int(((output["editorial_label_candidate"] == 0) & (output["nbs_stage_status"] == "unresolved_nbs_number")).sum())
    article_refs = int((output["article_evidence_status"] == "article_reference_present").sum())

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 6 → Part 2 → Stage 1 — SS2026 editorial normalization and NBS staging\n\n")
        handle.write("Execution date: 2026-12-05 (America/Los_Angeles)  \nStatus: **PASS WITH REVIEW FINDINGS**  \nExecution type: workbook transformation and read-only NBS lookup\n\n")
        handle.write(f"Input: `{INPUT}`  \nOutput: `{OUTPUT}`\n\n")
        handle.write("## Staging result\n\n")
        handle.write(f"- SS2026 rows staged: **{len(output)}**\n- Candidate positives: **{positive}**\n- Candidate negatives: **{negative}**\n- Article-reference rows: **{article_refs}**\n- NBS numbers mapped to `color_canonical`: **{mapped}**\n- NBS numbers unresolved: **{unresolved}**\n- Positive rows with unresolved NBS: **{positive_unresolved}**\n- Negative rows with unresolved NBS: **{negative_unresolved}**\n- Database NBS reference: `NBS-SP-440`\n\n")
        handle.write("## Transformations applied\n\n")
        handle.write("- Restricted the workbook to `season=SS`, `year=2026`.\n- Normalized season to `Spring` for database alignment.\n- Preserved source color IDs separately from authoritative canonical color IDs.\n- Mapped supplied `source_nbs_number` values to `color_canonical.iscc_nbs_number`.\n- Preserved unresolved NBS rows with explicit `unresolved_nbs_number` status.\n- Preserved candidate labels without approving them for database ingestion.\n- Flagged all candidate negative rows for complete article review.\n\n")
        handle.write("## Decision\n\n")
        handle.write("The normalized staging file is ready for Stage 2 review. It is not an ingestion file yet: candidate labels, unresolved NBS rows, and negative coverage still require policy review and linkage to the SS2026 prediction feature IDs.\n\n")
        handle.write("## Next action\n\n")
        handle.write("Proceed to Chapter 6 → Part 2 → Stage 2 to apply the complete-article review and `editorial_label` 0/1/NULL governance rules.\n")

    print(f"status=PASS WITH REVIEW FINDINGS rows={len(output)} mapped={mapped} unresolved={unresolved}")
    print(f"output={OUTPUT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
