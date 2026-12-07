#!/usr/bin/env python3
"""Retail Stage 2: normalize raw terms and map only defensible NBS matches."""

import csv
import re
import unicodedata
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage1output_retail_profile_raw_staging_20261130.csv"
REFERENCE = Path("/tmp/color_canonical_stage2.csv")
OUTPUT = ROOT / "files/stage2output_retail_nbs_normalized_mapped_20261130.csv"
REPORT = ROOT / "files/stage2output_retail_nbs_normalized_mapped_20261130.md"


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "").lower().strip()
    value = value.replace("&", " and ")
    value = re.sub(r"[\u2010-\u2015\-/_,;:|]+", " ", value)
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def main() -> None:
    if not INPUT.exists():
        raise SystemExit(f"Missing input: {INPUT}")
    if not REFERENCE.exists():
        raise SystemExit(f"Missing NBS reference: {REFERENCE}")

    canonical_by_term = {}
    with REFERENCE.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            canonical_by_term[normalize_term(row["canonical_name"])] = row

    status_counts = Counter()
    term_status = Counter()
    rows = []
    with INPUT.open(newline="", encoding="utf-8") as handle:
        for source in csv.DictReader(handle):
            normalized = normalize_term(source["source_color_text"])
            match = canonical_by_term.get(normalized)
            if match:
                status = "mapped_exact"
                confidence = "1.0"
            else:
                status = "unmapped_source_term"
                confidence = "0.0"
            result = dict(source)
            result.update(
                {
                    "normalized_color_term": normalized,
                    "iscc_nbs_number": match["iscc_nbs_number"] if match else "",
                    "iscc_nbs_level1": match["iscc_nbs_level1"] if match else "",
                    "iscc_nbs_level2": match["iscc_nbs_level2"] if match else "",
                    "iscc_nbs_level3": match["iscc_nbs_level3"] if match else "",
                    "nbs_mapping_status": status,
                    "nbs_mapping_confidence": confidence,
                    "nbs_mapping_version": match["nbs_mapping_version"] if match else "",
                    "nbs_reference_version": match["nbs_reference_version"] if match else "",
                    "mapping_basis": "exact_normalized_canonical_name" if match else "no_exact_canonical_match",
                    "staging_stage": "2",
                    "staging_status": "normalized_mapped",
                }
            )
            rows.append(result)
            status_counts[status] += 1
            term_status[(source["source_color_text"], normalized, status)] += 1

    fieldnames = list(rows[0].keys()) if rows else []
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    unique_terms = len({key[0] for key in term_status})
    exact_terms = len({key[0] for key in term_status if key[2] == "mapped_exact"})
    unmapped_terms = len({key[0] for key in term_status if key[2] == "unmapped_source_term"})
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Retail Stage 2 Output — Normalization and NBS Mapping\n\n")
        handle.write("**Mapping policy:** exact normalized matches to the 267-row `color_canonical` NBS reference only. No ambiguous retailer terms were forced into an NBS color.\n\n")
        handle.write(f"- Input rows: **{len(rows):,}**\n")
        handle.write(f"- Unique source terms: **{unique_terms:,}**\n")
        handle.write(f"- Unique terms mapped exactly: **{exact_terms:,}**\n")
        handle.write(f"- Unique terms without exact canonical match: **{unmapped_terms:,}**\n\n")
        handle.write("## Row-level status\n\n")
        handle.write("| Status | Rows |\n|---|---:|\n")
        for status, count in sorted(status_counts.items()):
            handle.write(f"| `{status}` | {count:,} |\n")
        handle.write("\n## Interpretation\n\n")
        handle.write("Normalization preserves the raw `source_color_text`. Exact matches receive the authoritative NBS number and hierarchy fields. Terms such as broad families, compounds, retailer-specific shades, and multi-color descriptions remain unmapped for controlled review in Stage 3.\n")


if __name__ == "__main__":
    main()
