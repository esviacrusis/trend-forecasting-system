"""Add measured-shade and nearest ISCC-NBS standard mapping to the three prominence exports."""
from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "AWS_Lambda_Pipeline" / "src"))
from pipeline.colorspace import ciede2000, hex_to_rgb, srgb_to_lab  # noqa: E402

OUT = ROOT / "Social_Color_Extractions" / "Color_Ext_Pipeline"
ISCC = ROOT / "ISCC-NBS_Colour_Standard.csv"
FILES = [
    OUT / "Instagram_Images_Color_Ext_prominence_20261123",
    OUT / "X_Images_Color_Ext_prominence_20261123",
    OUT / "Vogue_Images_Color_Ext_prominence_20261123",
]


def clean_hex(value: str) -> str:
    return str(value).strip().upper()


def build_mapping() -> tuple[dict[str, dict], int]:
    std = pd.read_csv(ISCC, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    std["_hex"] = std["Std hex"].map(clean_hex)
    std = std[std["_hex"].str.match(r"^#[0-9A-F]{6}$")].drop_duplicates("_hex").reset_index(drop=True)
    labs = srgb_to_lab([hex_to_rgb(h) for h in std["_hex"]])
    mapping = {}
    for measured in std["_hex"].tolist():
        mapping[measured] = None
    return {"std": std, "labs": labs}, len(std)


def map_frame(frame: pd.DataFrame, ref: dict) -> pd.DataFrame:
    std, labs = ref["std"], ref["labs"]
    cache: dict[str, tuple[str, str, str, float, str]] = {}

    def one(value: str) -> tuple[str, str, str, float, str]:
        measured = clean_hex(value)
        if not measured.startswith("#") or len(measured) != 7:
            return "", "", "", float("nan"), "unmapped"
        if measured not in cache:
            lab = srgb_to_lab([hex_to_rgb(measured)])[0]
            distances = ciede2000(lab, labs)
            i = int(distances.argmin())
            row = std.iloc[i]
            cache[measured] = (str(row["Std name (ISCC-NBS)"]), str(row["_hex"]),
                               str(row["Canonical colour (ISCC-NBS Level 1)"]), round(float(distances[i]), 4), "Mapped")
        return cache[measured]

    mapped = frame["centroid_hex"].map(one)
    vals = pd.DataFrame(mapped.tolist(), index=frame.index,
                        columns=["iscc_nbs_shade_name", "iscc_nbs_shade_hex", "iscc_nbs_l1_family",
                                 "iscc_nbs_delta_e_2000", "iscc_nbs_mapping_status"])
    frame = frame.copy()
    frame["measured_shade_name"] = frame.get("color_name", "")
    frame["measured_shade_hex"] = frame.get("centroid_hex", "")
    # Put the requested mapping fields together immediately after the measured shade fields.
    frame = frame.drop(columns=[c for c in ["iscc_nbs_shade_name", "iscc_nbs_shade_hex", "iscc_nbs_l1_family",
                                             "iscc_nbs_delta_e_2000", "iscc_nbs_mapping_status"] if c in frame])
    insert_at = frame.columns.get_loc("measured_shade_hex") + 1
    for col in reversed(vals.columns):
        frame.insert(insert_at, col, vals[col])
    return frame


def main() -> None:
    ref, n = build_mapping()
    print(f"ISCC-NBS reference colors used: {n}")
    for stem in FILES:
        source_csv = stem.with_suffix(".csv")
        output_stem = stem.with_name(stem.name + "_iscc_nbs")
        csv_path, xlsx_path = output_stem.with_suffix(".csv"), output_stem.with_suffix(".xlsx")
        frame = pd.read_csv(source_csv, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        frame = map_frame(frame, ref)
        frame.to_csv(csv_path, index=False, encoding="utf-8-sig")
        frame.to_excel(xlsx_path, index=False, engine="openpyxl")
        print(f"{csv_path.name}: {len(frame):,} rows | {frame['measured_shade_hex'].replace('', pd.NA).notna().sum():,} measured shades | updated CSV/XLSX")


if __name__ == "__main__":
    main()
