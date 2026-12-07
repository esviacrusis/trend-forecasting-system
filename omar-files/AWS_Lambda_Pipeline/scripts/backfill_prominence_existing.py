"""Backfill the already-exported prominence field without rerunning image extraction."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Social_Color_Extractions" / "Color_Ext_Pipeline"
STEMS = [
    "Instagram_Images_Color_Ext_prominence_20261123",
    "X_Images_Color_Ext_prominence_20261123",
    "Vogue_Images_Color_Ext_prominence_20261123",
    "Instagram_Images_Color_Ext_prominence_20261123_iscc_nbs",
    "X_Images_Color_Ext_prominence_20261123_iscc_nbs",
    "Vogue_Images_Color_Ext_prominence_20261123_iscc_nbs",
]

for stem in STEMS:
    csv_path, xlsx_path = OUT / f"{stem}.csv", OUT / f"{stem}.xlsx"
    frame = pd.read_csv(csv_path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    proportion = pd.to_numeric(frame["proportion"], errors="coerce")
    confidence = pd.to_numeric(frame["garment_confidence"], errors="coerce")
    frame["prominence_score"] = (proportion * confidence).round(6)
    frame.to_csv(csv_path, index=False, encoding="utf-8-sig")
    frame.to_excel(xlsx_path, index=False, engine="openpyxl")
    print(f"{stem}: {frame['prominence_score'].notna().sum():,}/{len(frame):,} populated")
