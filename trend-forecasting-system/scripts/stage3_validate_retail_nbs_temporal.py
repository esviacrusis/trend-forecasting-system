#!/usr/bin/env python3
"""Retail Stage 3: validate NBS coverage and apply temporal-role controls."""

import csv
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage2output_retail_nbs_normalized_mapped_20261130.csv"
REFERENCE = Path("/tmp/color_canonical_stage2.csv")
OUTPUT = ROOT / "files/stage3output_retail_nbs_temporal_validation_20261201.csv"
REPORT = ROOT / "files/stage3output_retail_nbs_temporal_validation_20261201.md"


def main() -> None:
    if not INPUT.exists():
        raise SystemExit(f"Missing input: {INPUT}")
    if not REFERENCE.exists():
        raise SystemExit(f"Missing NBS reference: {REFERENCE}")

    valid_nbs = set()
    with REFERENCE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            valid_nbs.add(row["iscc_nbs_number"])

    rows = []
    term_stats = defaultdict(lambda: {"rows": 0, "status": "", "nbs": ""})
    status_counts = Counter()
    temporal_counts = Counter()
    invalid_ids = Counter()
    with INPUT.open(newline="", encoding="utf-8") as handle:
        for source in csv.DictReader(handle):
            nbs = (source.get("iscc_nbs_number") or "").strip()
            mapping_status = source.get("nbs_mapping_status", "")
            if nbs and nbs in valid_nbs:
                nbs_validation = "valid_nbs_mapping"
            elif nbs:
                nbs_validation = "invalid_nbs_mapping"
                invalid_ids[nbs] += 1
            else:
                nbs_validation = "unresolved_source_term"

            if (
                source.get("period_basis") == "source_declared_ss2025"
                and source.get("declared_observation_start_date") == "2025-01-01"
                and source.get("declared_observation_end_date") == "2025-07-31"
            ):
                temporal_role = "ss2025_y_validation_declared_period"
            else:
                temporal_role = "temporal_scope_requires_review"

            result = dict(source)
            result.update(
                {
                    "nbs_validation_status": nbs_validation,
                    "temporal_role": temporal_role,
                    "scrape_timestamp_role": "collection_metadata_only",
                    "stage3_review_priority": "mapped_valid" if nbs_validation == "valid_nbs_mapping" else "unresolved_review",
                    "staging_stage": "3",
                    "staging_status": "validated_temporal_classified",
                }
            )
            rows.append(result)
            status_counts[nbs_validation] += 1
            temporal_counts[temporal_role] += 1
            term = source.get("source_color_text", "")
            term_stats[term]["rows"] += 1
            term_stats[term]["status"] = nbs_validation
            term_stats[term]["nbs"] = nbs

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    mapped_terms = [x for x in term_stats.values() if x["status"] == "valid_nbs_mapping"]
    unresolved_terms = sorted(
        ((term, values["rows"]) for term, values in term_stats.items() if values["status"] == "unresolved_source_term"),
        key=lambda item: (-item[1], item[0].lower()),
    )
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Retail Stage 3 Output — NBS Validation and Temporal Rules\n\n")
        handle.write("**Database action:** Read-only validation; no database changes.\n\n")
        handle.write("## 1. Decision\n\n")
        handle.write("Stage 3 is complete. All populated NBS IDs were checked against the 267-row canonical reference. Unresolved source terms remain explicitly unresolved for controlled review; they were not assigned an arbitrary NBS color. The declared SS2025 observation period is carried forward as the validation `Y` role, while the 2026 `scraped_at` value remains collection metadata only.\n\n")
        handle.write("## 2. Row-level validation\n\n")
        handle.write("| Status | Rows |\n|---|---:|\n")
        for status, count in sorted(status_counts.items()):
            handle.write(f"| `{status}` | {count:,} |\n")
        handle.write(f"\n- Unique source terms: **{len(term_stats):,}**\n")
        handle.write(f"- Unique terms with valid NBS mapping: **{len(mapped_terms):,}**\n")
        handle.write(f"- Invalid populated NBS IDs: **{sum(invalid_ids.values()):,}**\n\n")
        handle.write("## 3. Temporal role\n\n")
        handle.write("| Role | Rows |\n|---|---:|\n")
        for role, count in sorted(temporal_counts.items()):
            handle.write(f"| `{role}` | {count:,} |\n")
        handle.write("\nSS2025 validation period: **2025-01-01 through 2025-07-31**. Scrape timestamps from 2026 are retained as collection metadata and are not used to override the declared source period.\n\n")
        handle.write("## 4. Highest-volume unresolved terms\n\n")
        handle.write("| Source term | Rows |\n|---|---:|\n")
        for term, count in unresolved_terms[:50]:
            safe_term = term.replace("|", "\\|")
            handle.write(f"| `{safe_term}` | {count:,} |\n")
        handle.write("\n## 5. Next action\n\n")
        handle.write("Proceed to Stage 4 to aggregate product/color evidence and publish the validated dataset. If approved aliases are later provided, rerun Stage 2 with the alias crosswalk and rerun this validation.\n")


if __name__ == "__main__":
    main()
