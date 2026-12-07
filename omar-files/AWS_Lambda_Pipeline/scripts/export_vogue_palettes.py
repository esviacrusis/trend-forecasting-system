"""Export the raw garment colors detected on Vogue runway looks. Colors are the model's own clusters; the project
color lexicon is not used. color_name is a descriptive label computed from each color's own lightness / chroma /
hue (pipeline.color_names).

Reads results/<run_id>/image_clusters/vogue/ (K raw k-means clusters per look, written by the image Lambda) and
writes to runs/exports/ locally and to results/<run_id>/exports/ in the pipeline bucket:

  vogue_look_colors.csv              one row per look x cluster (the per-image colors as detected)
  vogue_designer_season_colors.csv   per designer x season: the look clusters re-clustered with a
                                     proportion-weighted k-means in CIELAB (--palette-k colors), so each look
                                     counts equally. share_of_garment = average share of a look's garment pixels;
                                     looks_with_color = looks with >= --min-look-share of their garment in it.

Usage: .venv-aws/Scripts/python.exe scripts/export_vogue_palettes.py --run-id full-02 [--palette-k 8]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from _common import PIPELINE_DIR, ensure_inside_pipeline

from pipeline import aggregate, layout, s3io
from pipeline.color_names import describe_lab
from pipeline.colorspace import kmeans, lab_to_srgb, rgb_to_hex

SEED = 42
SEASON_NAMES = {"SS": "Spring", "FW": "Fall"}
LAB = ["lab_l", "lab_a", "lab_b"]


def with_names(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.assign(color_name=[describe_lab(*row) for row in frame[LAB].to_numpy(dtype=np.float64)])


def describe(lab: np.ndarray) -> dict:
    l, a, b = (float(v) for v in lab)
    return {"hex": rgb_to_hex(lab_to_srgb(lab[None, :])[0]), "lab_l": round(l, 2), "lab_a": round(a, 2),
            "lab_b": round(b, 2), "chroma": round(float(np.hypot(a, b)), 2),
            "hue_deg": round(float(np.degrees(np.arctan2(b, a)) % 360), 1)}


def with_season(frame: pd.DataFrame) -> pd.DataFrame:
    window = frame["season_window"].astype(str)
    return frame.assign(designer=frame["brand"], season=window.str[:2].map(SEASON_NAMES),
                        year=window.str[2:].astype(int))


def look_colors(clusters: pd.DataFrame) -> pd.DataFrame:
    cols = ["designer", "season", "year", "season_window", "post_id", "garment_coverage", "cluster_rank", "hex",
            "color_name", *LAB, "chroma", "hue_deg", "proportion", "image_key"]
    return clusters[cols].rename(columns={"post_id": "look"}).sort_values(
        ["designer", "year", "season", "look", "cluster_rank"]).reset_index(drop=True)


def designer_palette(group: pd.DataFrame, k: int, min_look_share: float) -> list[dict]:
    looks = group["post_id"].nunique()
    weights = group["proportion"].to_numpy(dtype=np.float64)
    centers, labels = kmeans(group[LAB].to_numpy(dtype=np.float64), k, np.random.default_rng(SEED), n_init=5,
                             weights=weights)
    rows = []
    for j, center in enumerate(centers):
        members = group[labels == j]
        per_look = members.groupby("post_id")["proportion"].sum()
        rows.append({**describe(center), "share_of_garment": round(float(weights[labels == j].sum() / looks), 4),
                     "looks_with_color": int((per_look >= min_look_share).sum()), "looks_total": looks})
    rows.sort(key=lambda r: -r["share_of_garment"])
    for rank, row in enumerate(rows, start=1):
        row["palette_rank"] = rank
        row["pct_looks_with_color"] = round(100 * row["looks_with_color"] / looks, 1)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--palette-k", type=int, default=8, help="colors per designer x season")
    ap.add_argument("--min-look-share", type=float, default=0.05)
    args = ap.parse_args()

    clusters = aggregate.read_all(f"{layout.run_prefix(args.run_id)}image_clusters/vogue/", "part-")
    if clusters.empty:
        raise SystemExit(f"no vogue image_clusters under run {args.run_id}; run the image step for vogue first")
    clusters = with_names(with_season(clusters))

    keys = ["designer", "season", "year", "season_window"]
    palettes = [{**dict(zip(keys, key)), **row}
                for key, group in clusters.groupby(keys, sort=True)
                for row in designer_palette(group, args.palette_k, args.min_look_share)]
    palette_cols = keys + ["looks_total", "palette_rank", "hex", "color_name", *LAB, "chroma", "hue_deg",
                           "share_of_garment", "looks_with_color", "pct_looks_with_color"]
    outputs = {"vogue_designer_season_colors": with_names(pd.DataFrame(palettes))[palette_cols],
               "vogue_look_colors": look_colors(clusters)}

    out_dir = ensure_inside_pipeline(PIPELINE_DIR / "runs" / "exports")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, frame in outputs.items():
        path = ensure_inside_pipeline(out_dir / f"{name}.csv")
        frame.to_csv(path, index=False, encoding="utf-8")
        s3io.write_csv(frame, layout.export_key(args.run_id, name))
        print(f"{name}: {len(frame)} rows -> {path} and s3 {layout.export_key(args.run_id, name)}")


if __name__ == "__main__":
    main()
