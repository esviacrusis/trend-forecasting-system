#!/usr/bin/env python3
"""Stage 3 validation for the Pantone-assisted retail term crosswalk."""

import csv
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = Path("/Users/eric/Downloads/stage2output_retail_pantone_nbs_mapped_20261201.csv")
REFERENCE = Path("/tmp/color_canonical_stage2.csv")
OUTPUT = ROOT / "files/stage3output_retail_pantone_nbs_temporal_validation_20261201.csv"
REPORT = ROOT / "files/stage3output_retail_pantone_nbs_temporal_validation_20261201.md"


def main() -> None:
    if not INPUT.exists():
        raise SystemExit(f"Missing input: {INPUT}")
    if not REFERENCE.exists():
        raise SystemExit(f"Missing NBS reference: {REFERENCE}")

    canonical = {}
    with REFERENCE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            canonical[row["iscc_nbs_number"]] = row

    rows = []
    status_counts = Counter()
    row_coverage = 0
    with INPUT.open(newline="", encoding="utf-8-sig") as handle:
        for source in csv.DictReader(handle):
            row_count = int(source["row_count"])
            row_coverage += row_count
            ids = list(dict.fromkeys(re.findall(r"NBS ID\s+(\d+)", source.get("nbs_mapping_status", ""))))
            invalid_ids = [value for value in ids if value not in canonical]
            if invalid_ids:
                validation_status = "invalid_nbs_candidate"
                accepted_id = ""
            elif len(ids) == 1:
                validation_status = "accepted_single_nbs_candidate"
                accepted_id = ids[0]
            elif len(ids) > 1:
                validation_status = "ambiguous_multiple_nbs_candidates"
                accepted_id = ""
            elif "no single" in source.get("nbs_mapping_status", "").lower():
                validation_status = "no_single_nbs_match"
                accepted_id = ""
            else:
                validation_status = "manual_nbs_review_required"
                accepted_id = ""

            nbs = canonical.get(accepted_id, {})
            result = dict(source)
            result.update(
                {
                    "candidate_nbs_ids": " | ".join(ids),
                    "accepted_iscc_nbs_number": accepted_id,
                    "accepted_iscc_nbs_level1": nbs.get("iscc_nbs_level1", ""),
                    "accepted_iscc_nbs_level2": nbs.get("iscc_nbs_level2", ""),
                    "accepted_iscc_nbs_level3": nbs.get("iscc_nbs_level3", ""),
                    "nbs_validation_status": validation_status,
                    "nbs_validation_confidence": "1.0" if validation_status == "accepted_single_nbs_candidate" else "0.0",
                    "temporal_role": "ss2025_y_validation_declared_period",
                    "declared_observation_start_date": "2025-01-01",
                    "declared_observation_end_date": "2025-07-31",
                    "period_basis": "source_declared_ss2025",
                    "staging_stage": "3",
                    "staging_status": "pantone_crosswalk_validated",
                }
            )
            rows.append(result)
            status_counts[validation_status] += 1

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Retail Stage 3 Output — Pantone-Assisted NBS Validation\n\n")
        handle.write("**Database action:** Read-only validation; no database changes.\n\n")
        handle.write("## Decision\n\n")
        handle.write("The Pantone-assisted Stage 2 crosswalk was validated against the 267-row NBS canonical reference. A single valid NBS candidate is accepted; multiple candidates remain ambiguous; manual/no-match terms remain unresolved.\n\n")
        handle.write(f"- Unique input terms: **{len(rows):,}**\n")
        handle.write(f"- Retail rows represented: **{row_coverage:,}**\n")
        handle.write("- Declared observation period: **2025-01-01 through 2025-07-31**\n\n")
        handle.write("## Validation status\n\n")
        handle.write("| Status | Terms |\n|---|---:|\n")
        for status, count in sorted(status_counts.items()):
            handle.write(f"| `{status}` | {count:,} |\n")
        handle.write("\n## Rules\n\n")
        handle.write("- Accepted mappings have one valid NBS ID and can flow into the next aggregate stage.\n")
        handle.write("- Multiple NBS candidates are not assigned to a single color.\n")
        handle.write("- Pantone is retained as mapping evidence, not as the canonical key.\n")
        handle.write("- The original source term and Pantone review text remain preserved.\n\n")
        handle.write("## Next step\n\n")
        handle.write("Rerun Stage 4 aggregation using only `accepted_single_nbs_candidate` terms. Keep ambiguous, manual-review, and no-match terms in the unresolved audit output.\n")


if __name__ == "__main__":
    main()
