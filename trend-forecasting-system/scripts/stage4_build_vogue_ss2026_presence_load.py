"""Build the SS2026 Vogue runway_color_presence load file.

Stage 4 policy:
* Resolve color_id through the authoritative NBS number, never source text.
* Collapse rows that share the database natural key
  (show_id, look_id, color_id, run_id).
* Preserve the strongest observed prominence with max(prominence_score).
* Sum source occurrences for the collapsed presence.
* Generate a stable UUID5 from the final natural key.
* Write an audit crosswalk so no source observations are silently discarded.
"""

from __future__ import annotations

import csv
import os
import uuid
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "files/stage1output_vogue_ss2026_with_ingestion_run_uuid_20261204.csv"
REFERENCE = Path("/tmp/color_canonical_stage2.csv")
OUTPUT = ROOT / "files/stage4output_vogue_ss2026_runway_color_presence_load_20261204.csv"
AUDIT = ROOT / "files/stage4output_vogue_ss2026_runway_color_presence_aggregation_audit_20261204.csv"
REPORT = ROOT / "files/stage4output_vogue_ss2026_runway_color_presence_load_20261204.md"

LOAD_FIELDS = [
    "presence_id",
    "show_id",
    "look_id",
    "color_id",
    "source_level",
    "prominence_score",
    "occurrences",
    "run_id",
    "iscc_nbs_number",
]

AUDIT_FIELDS = [
    "presence_id",
    "show_id",
    "look_id",
    "color_id",
    "iscc_nbs_number",
    "run_id",
    "source_row_count",
    "source_presence_ids",
    "source_color_ids",
    "source_color_names",
    "source_prominence_scores",
    "source_occurrences",
    "aggregation_policy",
]


def stable_presence_id(show_id: str, look_id: str, color_id: str, run_id: str) -> str:
    key = f"vogue|presence|{show_id}|{look_id}|{color_id}|{run_id}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, key))


def main() -> None:
    with REFERENCE.open(newline="", encoding="utf-8") as handle:
        nbs_to_color_id = {
            int(row["iscc_nbs_number"]): row["color_id"]
            for row in csv.DictReader(handle)
        }

    with INPUT.open(newline="", encoding="utf-8") as handle:
        source_rows = list(csv.DictReader(handle))

    groups: dict[tuple[str, str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in source_rows:
        nbs_number = int(row["iscc_nbs_number"])
        if nbs_number not in nbs_to_color_id:
            raise ValueError(f"NBS number {nbs_number} is not in the canonical reference")
        canonical_color_id = str(nbs_to_color_id[nbs_number])
        row["canonical_color_id"] = canonical_color_id
        key = (row["show_id"], row["look_id"], canonical_color_id, row["run_id"])
        groups[key].append(row)

    load_rows: list[dict[str, str]] = []
    audit_rows: list[dict[str, str]] = []
    for (show_id, look_id, color_id, run_id), rows in groups.items():
        nbs_numbers = {row["iscc_nbs_number"] for row in rows}
        if len(nbs_numbers) != 1:
            raise ValueError(f"Canonical key has multiple NBS numbers: {nbs_numbers}")
        nbs_number = next(iter(nbs_numbers))
        presence_id = stable_presence_id(show_id, look_id, color_id, run_id)
        max_prominence = max(float(row["prominence_score"]) for row in rows)
        total_occurrences = sum(int(float(row["occurrences"])) for row in rows)
        source_levels = sorted({row["source_level"] for row in rows})

        load_rows.append(
            {
                "presence_id": presence_id,
                "show_id": show_id,
                "look_id": look_id,
                "color_id": color_id,
                "source_level": source_levels[0] if len(source_levels) == 1 else "garment",
                "prominence_score": f"{max_prominence:.6f}",
                "occurrences": str(total_occurrences),
                "run_id": run_id,
                "iscc_nbs_number": nbs_number,
            }
        )
        audit_rows.append(
            {
                "presence_id": presence_id,
                "show_id": show_id,
                "look_id": look_id,
                "color_id": color_id,
                "iscc_nbs_number": nbs_number,
                "run_id": run_id,
                "source_row_count": str(len(rows)),
                "source_presence_ids": ";".join(row["presence_id_simulated"] for row in rows),
                "source_color_ids": ";".join(row["color_id"] for row in rows),
                "source_color_names": ";".join(row["color_name"] for row in rows),
                "source_prominence_scores": ";".join(row["prominence_score"] for row in rows),
                "source_occurrences": ";".join(row["occurrences"] for row in rows),
                "aggregation_policy": "max prominence_score; sum occurrences; stable UUID5 presence_id",
            }
        )

    load_rows.sort(key=lambda row: (row["show_id"], row["look_id"], int(row["color_id"])))
    audit_rows.sort(key=lambda row: (row["show_id"], row["look_id"], int(row["color_id"])))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=LOAD_FIELDS)
        writer.writeheader()
        writer.writerows(load_rows)
    with AUDIT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=AUDIT_FIELDS)
        writer.writeheader()
        writer.writerows(audit_rows)

    duplicate_groups = sum(1 for rows in groups.values() if len(rows) > 1)
    duplicate_extra_rows = sum(len(rows) - 1 for rows in groups.values())
    with REPORT.open("w", encoding="utf-8") as handle:
        handle.write("# Chapter 4 → Part 2 → Stage 4 — SS2026 Vogue presence load\n\n")
        handle.write("Execution date: 2026-12-04 (America/Los_Angeles)\n\n")
        handle.write("## Result\n\n")
        handle.write(f"- Source rows reviewed: **{len(source_rows):,}**\n")
        handle.write(f"- Final database natural-key rows: **{len(load_rows):,}**\n")
        handle.write(f"- Duplicate natural-key groups aggregated: **{duplicate_groups:,}**\n")
        handle.write(f"- Extra source rows collapsed: **{duplicate_extra_rows:,}**\n")
        handle.write(f"- Final presence IDs: **{len({row['presence_id'] for row in load_rows}):,} unique UUID5 values**\n")
        handle.write("- NBS-to-canonical policy: `iscc_nbs_number → color_canonical.color_id`\n")
        handle.write("- Duplicate policy: `prominence_score = max(source values)`; `occurrences = sum(source values)`\n")
        handle.write("- Audit crosswalk written separately; no source observation was silently dropped.\n\n")
        handle.write("## Files\n\n")
        handle.write(f"- Load file: `{OUTPUT.name}`\n")
        handle.write(f"- Aggregation audit: `{AUDIT.name}`\n")
        handle.write("\n## Database status\n\n")
        handle.write("This stage only creates validated load artifacts. No `shows`, `looks`, or `runway_color_presence` rows were inserted.\n")

    print(f"source_rows={len(source_rows)} final_rows={len(load_rows)} duplicate_groups={duplicate_groups} extra_rows={duplicate_extra_rows}")
    print(f"load={OUTPUT}")
    print(f"audit={AUDIT}")
    print(f"report={REPORT}")


if __name__ == "__main__":
    main()
