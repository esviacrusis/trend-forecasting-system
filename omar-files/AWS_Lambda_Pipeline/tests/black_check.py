"""Visual audit of pixels named "black" (no AWS writes; reads image indexes from S3, images from local disk).

For a seeded sample of images from a cached run (runs/<run_id>_image_colors.csv.gz), writes
original | garment mask | garment pixels named black (red) to runs/black_check/.
Usage: .venv-aws/Scripts/python.exe tests/black_check.py --run-id full-02 [--per-group 6]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from _common import PIPELINE_DIR, PROJECT_ROOT, ensure_inside_pipeline  # noqa: E402

os.environ.setdefault("MODEL_PATH", str(PIPELINE_DIR / "models" / "segformer_b2_clothes.onnx"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from pipeline import image_colors as ic  # noqa: E402
from pipeline import layout, s3io  # noqa: E402
from pipeline.social import canonical_colors  # noqa: E402

OUT_DIR = ensure_inside_pipeline(PIPELINE_DIR / "runs" / "black_check")


def sample(run_id: str, per_group: int) -> pd.DataFrame:
    rows = pd.read_csv(PIPELINE_DIR / "runs" / f"{run_id}_image_colors.csv.gz",
                       usecols=["platform", "brand", "image_key", "color_rank", "color_id", "proportion"])
    main = rows[rows.color_rank == 1].set_index("image_key").color_id
    black = rows[rows.color_id == "black"].groupby("image_key").proportion.sum()
    images = rows.drop_duplicates("image_key")[["platform", "brand", "image_key"]].set_index("image_key")
    images["main"], images["black"] = main, black.reindex(images.index).fillna(0)
    groups = {
        "black_main": images[images.main == "black"],
        "black_minor_dark_main": images[images.main.isin(["charcoal", "taupe", "espresso"]) & (images.black >= .15)],
    }
    picks = [g.sample(min(per_group, len(g)), random_state=7).assign(group=name) for name, g in groups.items()]
    return pd.concat(picks).reset_index()


def local_path(platform: str, brand: str, image_key: str, cache: dict) -> Path:
    if (platform, brand) not in cache:
        index = s3io.read_csv(layout.image_index_key(platform, brand))
        cache[(platform, brand)] = dict(zip(index.image_key, index.source_file))
    return PROJECT_ROOT / Path(cache[(platform, brand)][image_key].replace("\\", "/"))


def render(path: Path, lexicon: ic.LexiconLab, out: Path) -> str:
    image = ic.load_image(path.read_bytes())
    mask = ic.gm.garment_mask(ic.gm.label_map(image))
    arr = np.asarray(image)
    faded = arr.copy()
    faded[~mask] = (faded[~mask] * 0.15 + 255 * 0.85).astype(np.uint8)

    pixels = arr[mask].reshape(-1, 3)
    palette = ic.named_palette(pixels, lexicon)
    centers = np.stack([p["center"] for p in palette])
    lab = ic.srgb_to_lab(pixels.astype(np.float64))
    nearest = np.argmin(((lab[:, None, :] - centers[None]) ** 2).sum(-1), axis=1)
    is_black = np.array([p["color"]["color_id"] == "black" for p in palette])[nearest]
    marked = np.full_like(arr, 235)
    garment = arr[mask].copy()
    garment[is_black] = (255, 0, 0)
    marked[mask] = garment

    w, h = image.size
    canvas = Image.new("RGB", (w * 3, h + 24), "white")
    for i, panel in enumerate((arr, faded, marked)):
        canvas.paste(Image.fromarray(panel), (w * i, 24))
    label = ", ".join(f"{p['color']['color_id']} {p['proportion']:.0%}" for p in palette)
    ImageDraw.Draw(canvas).text((6, 6), label, fill="black")
    canvas.save(out, quality=85)
    return label


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--per-group", type=int, default=6)
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lexicon, cache = ic.LexiconLab(canonical_colors()), {}
    for i, row in sample(args.run_id, args.per_group).iterrows():
        path = local_path(row.platform, row.brand, row.image_key, cache)
        out = OUT_DIR / f"{row.group}_{i:02d}_{row.platform}_{path.stem}.jpg"
        print(f"{out.name}: {render(path, lexicon, out)}")
    print(f"previews in {OUT_DIR}")


if __name__ == "__main__":
    main()
