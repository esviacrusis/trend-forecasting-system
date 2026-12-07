"""Combine prior Vogue SS2024/SS2025 rows with filtered SS2026 Lambda results."""
from __future__ import annotations

from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "AWS_Lambda_Pipeline" / "src"))
from pipeline.colorspace import ciede2000, hex_to_rgb, srgb_to_lab  # noqa: E402

OUT = ROOT / "Social_Color_Extractions" / "Color_Ext_Pipeline"
OLD = OUT / "Vogue_Images_Color_Ext_prominence_20261123_iscc_nbs_V2.csv"
NEW = OUT / "Vogue_Images_Color_Ext_prominence_vogue-ss2026-20261203_filtered.csv"
ISCC = ROOT / "ISCC-NBS_Colour_Standard.csv"


def clean_hex(v: object) -> str:
    return str(v).strip().upper()


def map_2026(frame: pd.DataFrame) -> pd.DataFrame:
    std = pd.read_csv(ISCC, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    std["_hex"] = std["Std hex"].map(clean_hex)
    std = std[std["_hex"].str.match(r"^#[0-9A-F]{6}$")].drop_duplicates("_hex").reset_index(drop=True)
    labs = srgb_to_lab([hex_to_rgb(h) for h in std["_hex"]])
    cache = {}

    def one(value: object):
        measured = clean_hex(value)
        if not measured.startswith("#") or len(measured) != 7:
            return "", "", "", "", "unmapped"
        if measured not in cache:
            lab = srgb_to_lab([hex_to_rgb(measured)])[0]
            distances = ciede2000(lab, labs)
            i = int(distances.argmin())
            row = std.iloc[i]
            cache[measured] = (
                str(row["Std name (ISCC-NBS)"]), str(row["_hex"]),
                str(row["Canonical colour (ISCC-NBS Level 1)"]), round(float(distances[i]), 4), "Mapped"
            )
        return cache[measured]

    out = frame.copy()
    out["measured_shade_name"] = out.get("color_name", "")
    out["measured_shade_hex"] = out.get("centroid_hex", "")
    mapped = out["centroid_hex"].map(one)
    vals = pd.DataFrame(mapped.tolist(), index=out.index, columns=[
        "iscc_nbs_shade_name", "iscc_nbs_shade_hex", "iscc_nbs_l1_family",
        "iscc_nbs_delta_e_2000", "iscc_nbs_mapping_status"
    ])
    for col in vals:
        out[col] = vals[col]
    return out


def main() -> None:
    old = pd.read_csv(OLD, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    old = old[old["season_window"].isin(["SS2024", "SS2025"])].copy()
    new = map_2026(pd.read_csv(NEW, dtype=str, keep_default_na=False, encoding="utf-8-sig"))

    columns = list(dict.fromkeys(list(old.columns) + list(new.columns)))
    old = old.reindex(columns=columns, fill_value="")
    new = new.reindex(columns=columns, fill_value="")
    combined = pd.concat([old, new], ignore_index=True)

    stem = OUT / "Vogue_Images_Color_Ext_prominence_SS2024_SS2025_SS2026_iscc_nbs_combined"
    combined.to_csv(stem.with_suffix(".csv"), index=False, encoding="utf-8-sig")
    combined.to_excel(stem.with_suffix(".xlsx"), index=False, engine="openpyxl")
    print(f"SS2024/SS2025 rows added: {len(old):,}")
    print(f"SS2026 rows mapped: {len(new):,} across {new['image_key'].nunique():,} images")
    print(f"Combined rows: {len(combined):,}")
    print(stem.with_suffix(".xlsx"))


if __name__ == "__main__":
    main()
