"""Stage 2: normalize the NBS-aligned Google Trends weekly package.

This creates a destination-compatible staging file for the approved SS2025
feature window. EXT interest_index is authoritative because it is the
rescaled analytical value and the destination column is integer. Multiple
rank-group rows at the same date/color grain are averaged and rounded.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


START = "2024-08-01"
END = "2024-11-30"
BASE = Path(__file__).resolve().parents[1]
CORE_PATH = BASE / "files/gt_timeseries_mapped_womensclothing_2023_2025_weekly_CORE_nbs_aligned.csv"
EXT_PATH = BASE / "files/gt_timeseries_ext_womensclothing_2023_2025_weekly_nbs_aligned.csv"
OUTPUT_PATH = BASE / "files/stage2output_google_trends_timeseries_nbs_weekly_20261201.csv"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def rounded_integer(value: float) -> int:
    return int(value + 0.5)


def main() -> None:
    core = [r for r in read_csv(CORE_PATH) if START <= r["date"] <= END]
    ext = [r for r in read_csv(EXT_PATH) if START <= r["date"] <= END]

    core_by_key = defaultdict(list)
    ext_by_key = defaultdict(list)
    for row in core:
        core_by_key[(row["date"], row["color_id"], row["rank_group"])].append(row)
    for row in ext:
        ext_by_key[(row["date"], row["color_id"], row["rank_group"])].append(row)

    if set(core_by_key) != set(ext_by_key):
        raise ValueError("CORE and EXT keys do not reconcile in the target window")
    for key in core_by_key:
        if len(core_by_key[key]) != 1 or len(ext_by_key[key]) != 1:
            raise ValueError(f"Duplicate source key requires review: {key}")

    grouped = defaultdict(list)
    for key, ext_rows in ext_by_key.items():
        date, color_id, _rank_group = key
        c = core_by_key[key][0]
        e = ext_rows[0]
        grouped[(date, color_id)].append((c, e))

    fields = [
        "keyword", "color_id", "date", "interest_index", "geography",
        "time_window", "is_partial", "source_color_id", "canonical_name",
        "iscc_nbs_number", "iscc_nbs_level1", "iscc_nbs_level2",
        "iscc_nbs_level3", "category", "mapping_status", "rank_groups",
        "source_observation_count", "source_core_value_mean", "rescale_factors",
        "use_for_analysis", "low_data_flag", "partial_week_flag",
        "outlier_flag", "source_run_label", "source_file", "nbs_mapping_version",
        "nbs_reference_version", "run_id",
    ]

    output_rows = []
    for (date, color_id), pairs in sorted(grouped.items()):
        c, e = pairs[0]
        ext_values = [float(item[1]["interest_index"]) for item in pairs]
        core_values = [float(item[0]["google_trends_value"]) for item in pairs]
        rank_groups = sorted({item[1]["rank_group"] for item in pairs})
        output_rows.append({
            "keyword": c["canonical_name"],
            "color_id": color_id,
            "date": date,
            "interest_index": str(rounded_integer(sum(ext_values) / len(ext_values))),
            "geography": e["geography"],
            "time_window": e["time_grain"],
            "is_partial": "true" if e["partial_week_flag"].upper() == "Y" else "false",
            "source_color_id": e["source_color_id"],
            "canonical_name": e["canonical_name"],
            "iscc_nbs_number": e["iscc_nbs_number"],
            "iscc_nbs_level1": e["iscc_nbs_level1"],
            "iscc_nbs_level2": e["iscc_nbs_level2"],
            "iscc_nbs_level3": e["iscc_nbs_level3"],
            "category": e["category"],
            "mapping_status": e["mapping_status"],
            "rank_groups": ";".join(rank_groups),
            "source_observation_count": str(len(pairs)),
            "source_core_value_mean": f"{sum(core_values) / len(core_values):.6f}",
            "rescale_factors": ";".join(sorted({item[1]["rescale_factor"] for item in pairs})),
            "use_for_analysis": "Y" if all(item[1]["use_for_analysis"].upper() == "Y" for item in pairs) else "N",
            "low_data_flag": "Y" if any(item[1]["low_data_flag"].upper() == "Y" for item in pairs) else "N",
            "partial_week_flag": "Y" if any(item[1]["partial_week_flag"].upper() == "Y" for item in pairs) else "N",
            "outlier_flag": "Y" if any(item[1]["outlier_flag"].upper() == "Y" for item in pairs) else "N",
            "source_run_label": e["source_run_label"],
            "source_file": e["source_file"],
            "nbs_mapping_version": e["nbs_mapping_version"],
            "nbs_reference_version": e["nbs_reference_version"],
            "run_id": "",
        })

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"WROTE {OUTPUT_PATH}")
    print(f"SOURCE_CORE_ROWS {len(core)}")
    print(f"SOURCE_EXT_ROWS {len(ext)}")
    print(f"OUTPUT_ROWS {len(output_rows)}")
    print(f"MULTI_RANK_GRAINS {sum(1 for row in output_rows if int(row['source_observation_count']) > 1)}")
    print(f"COLORS {len({row['color_id'] for row in output_rows})}")


if __name__ == "__main__":
    main()
