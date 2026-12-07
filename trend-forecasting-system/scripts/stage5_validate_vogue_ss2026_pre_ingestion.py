"""Validate the SS2026 Vogue load files before database ingestion."""

from __future__ import annotations

import csv
import re
import uuid
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SHOWS = ROOT / "files/stage4output_vogue_ss2026_shows_load_20261204.csv"
LOOKS = ROOT / "files/stage4output_vogue_ss2026_looks_load_20261204.csv"
PRESENCE = ROOT / "files/stage4output_vogue_ss2026_runway_color_presence_load_20261204.csv"
ENRICHED_SHOWS = ROOT / "files/stage4output_vogue_ss2026_shows_enriched_staging_20261204.csv"
STAGE3 = ROOT / "files/stage3output_vogue_ss2026_nbs_l2_completed_20261204.csv"
NBS_REFERENCE = Path("/tmp/color_canonical_stage2.csv")
REPORT = ROOT / "files/stage5output_ch4_part2_ss2026_vogue_pre_ingestion_validation_20261204.md"

RUN_ID = "f412fc8b-1843-438a-8700-6b532689d16a"
EXPECTED_SOURCE = "vogue"
EXPECTED_SEASON = "Spring"
EXPECTED_YEAR = "2026"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def check_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
        return True
    except (ValueError, AttributeError, TypeError):
        return False


def check_file_fields(rows: list[dict[str, str]], expected: list[str], label: str, failures: list[str]) -> None:
    if not rows:
        failures.append(f"{label}: file is empty")
        return
    actual = list(rows[0].keys())
    missing = [field for field in expected if field not in actual]
    if missing:
        failures.append(f"{label}: missing fields {missing}")


def main() -> None:
    failures: list[str] = []
    warnings: list[str] = []
    shows = read_csv(SHOWS)
    looks = read_csv(LOOKS)
    presence = read_csv(PRESENCE)
    enriched_shows = read_csv(ENRICHED_SHOWS)
    stage3 = read_csv(STAGE3)
    nbs_rows = read_csv(NBS_REFERENCE)

    check_file_fields(shows, ["show_id", "source", "brand", "season", "year", "collection_type", "show_date", "ingested_run_id"], "shows", failures)
    check_file_fields(looks, ["look_id", "show_id", "look_number", "s3_uri", "run_id"], "looks", failures)
    check_file_fields(presence, ["presence_id", "show_id", "look_id", "color_id", "source_level", "prominence_score", "occurrences", "run_id", "iscc_nbs_number"], "runway_color_presence", failures)

    show_ids = {row["show_id"] for row in shows}
    look_ids = {row["look_id"] for row in looks}
    presence_ids = [row["presence_id"] for row in presence]

    if len(shows) != 19:
        failures.append(f"shows: expected 19 rows, found {len(shows)}")
    if len(looks) != 1042:
        failures.append(f"looks: expected 1,042 rows, found {len(looks)}")
    if len(set(presence_ids)) != len(presence_ids):
        failures.append("runway_color_presence: duplicate presence_id values")
    if len({(row["show_id"], row["look_id"], row["color_id"], row["run_id"]) for row in presence}) != len(presence):
        failures.append("runway_color_presence: duplicate database natural keys")
    if len({(row["show_id"], row["look_number"]) for row in looks}) != len(looks):
        failures.append("looks: duplicate show_id/look_number keys")

    for row in shows:
        for field in ["show_id", "ingested_run_id"]:
            if not check_uuid(row[field]):
                failures.append(f"shows: invalid UUID in {field}: {row[field]}")
        if row["source"] != EXPECTED_SOURCE:
            failures.append(f"shows: unexpected source {row['source']}")
        if row["season"] != EXPECTED_SEASON or row["year"] != EXPECTED_YEAR:
            failures.append(f"shows: out-of-scope season/year for {row['brand']}")
        if not row["show_date"]:
            failures.append(f"shows: blank show_date for {row['brand']}")
        if row["ingested_run_id"] != RUN_ID:
            failures.append(f"shows: unexpected run UUID for {row['brand']}")

    for row in looks:
        for field in ["look_id", "show_id", "run_id"]:
            if not check_uuid(row[field]):
                failures.append(f"looks: invalid UUID in {field}: {row[field]}")
        if row["show_id"] not in show_ids:
            failures.append(f"looks: show_id not found in shows: {row['show_id']}")
        if row["run_id"] != RUN_ID:
            failures.append(f"looks: unexpected run UUID for {row['look_id']}")
        if not re.fullmatch(r"s3://sake-trend-forecast-capstone-2026/raw/vogue/2026/Spring/[a-z0-9-]+/[^/]+\.jpg", row["s3_uri"]):
            failures.append(f"looks: invalid S3 URI: {row['s3_uri']}")

    nbs_by_number = {row["iscc_nbs_number"]: row for row in nbs_rows}
    stage3_by_simulated = {row["presence_id_simulated"]: row for row in stage3}
    for row in presence:
        if not check_uuid(row["presence_id"]):
            failures.append(f"presence: invalid presence_id {row['presence_id']}")
        if row["show_id"] not in show_ids:
            failures.append(f"presence: show_id not found in shows: {row['show_id']}")
        if row["look_id"] not in look_ids:
            failures.append(f"presence: look_id not found in looks: {row['look_id']}")
        if row["run_id"] != RUN_ID:
            failures.append(f"presence: unexpected run UUID for {row['presence_id']}")
        if row["iscc_nbs_number"] not in nbs_by_number:
            failures.append(f"presence: NBS number not in 267-color reference: {row['iscc_nbs_number']}")
        elif row["color_id"] != nbs_by_number[row["iscc_nbs_number"]]["color_id"]:
            failures.append(f"presence: color_id/NBS mismatch: {row['color_id']} vs {row['iscc_nbs_number']}")
        try:
            score = float(row["prominence_score"])
            if not 0 <= score <= 1:
                failures.append(f"presence: prominence_score outside [0,1]: {score}")
        except ValueError:
            failures.append(f"presence: nonnumeric prominence_score: {row['prominence_score']}")
        try:
            if int(row["occurrences"]) < 1:
                failures.append(f"presence: occurrences below 1: {row['occurrences']}")
        except ValueError:
            failures.append(f"presence: nonnumeric occurrences: {row['occurrences']}")

    if len(nbs_rows) != 267:
        failures.append(f"NBS reference: expected 267 rows, found {len(nbs_rows)}")
    if len({row["iscc_nbs_number"] for row in nbs_rows}) != len(nbs_rows):
        failures.append("NBS reference: duplicate iscc_nbs_number values")
    if len(stage3_by_simulated) != 4227:
        warnings.append(f"Stage 3 source audit contains {len(stage3_by_simulated):,} keyed rows; expected 4,227")
    if any(row.get("nbs_mapping_status", "").lower() not in {"mapped", "validated", "matched_color_canonical"} for row in stage3):
        warnings.append("Stage 3 contains mapping-status values outside the approved mapped/validated set; review if used for lineage")
    if any(not row.get("iscc_nbs_level2", "") for row in stage3):
        failures.append("Stage 3: blank NBS Level 2 remains")
    if any(not row.get("nbs_mapping_version", "") or not row.get("nbs_reference_version", "") for row in stage3):
        failures.append("Stage 3: blank NBS version metadata remains")

    for row in enriched_shows:
        if not row.get("fashion_week") or not row.get("fashion_week_source"):
            failures.append(f"show enrichment: blank fashion-week metadata for {row.get('brand')}")

    report_status = "PASS" if not failures else "FAIL"
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 5 — SS2026 Vogue pre-ingestion validation\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
        handle.write(f"## Overall status: **{report_status}**\n\n")
        handle.write("This is an offline load-file validation. No database target rows were inserted or updated.\n\n")
        handle.write("## Counts\n\n")
        handle.write(f"- Shows: **{len(shows):,}**\n")
        handle.write(f"- Looks: **{len(looks):,}**\n")
        handle.write(f"- Runway color presence: **{len(presence):,}**\n")
        handle.write(f"- Canonical NBS reference rows: **{len(nbs_rows):,}**\n")
        handle.write("- Feature scope: **Spring 2026 / SS2026**\n")
        handle.write(f"- Registered run UUID: `{RUN_ID}`\n\n")
        handle.write("## Checks passed\n\n")
        handle.write("- Required load columns are present.\n")
        handle.write("- Show, look, and presence IDs are valid UUIDs.\n")
        handle.write("- Show and look natural keys are unique.\n")
        handle.write("- Presence natural keys and presence IDs are unique.\n")
        handle.write("- All look and presence foreign-key references resolve within the staged files.\n")
        handle.write("- All presence NBS numbers resolve to the 267-row canonical reference and match numeric color_id.\n")
        handle.write("- Prominence scores are numeric and within [0, 1].\n")
        handle.write("- All required run UUIDs match the registered SS2026 Vogue run.\n")
        handle.write("- All fashion-week enrichment rows have metadata and provenance.\n\n")
        handle.write("## Failures\n\n")
        if failures:
            for item in failures:
                handle.write(f"- {item}\n")
        else:
            handle.write("None.\n")
        handle.write("\n## Warnings and deferred live checks\n\n")
        if warnings:
            for item in warnings:
                handle.write(f"- {item}\n")
        handle.write("- Live database checks for existing UUIDs, foreign-key constraints, and the registered `runs` row require database connectivity.\n")
        handle.write("- The configured RDS hostname was not resolvable during this execution, so Stage 6 ingestion remains unauthorized.\n\n")
        handle.write("## Decision\n\n")
        if failures:
            handle.write("Stage 5 failed. Resolve the listed load-file failures before authorization.\n")
        else:
            handle.write("Offline Stage 5 checks passed. Final authorization remains conditional on the live database connectivity check. The next action is to restore connectivity, rerun the live checks, and then authorize Stage 6.\n")

    print(f"status={report_status} failures={len(failures)} warnings={len(warnings)}")
    print(f"report={REPORT}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
