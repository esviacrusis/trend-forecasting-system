"""Visual check of the garment mask on local images (no AWS calls).

Writes side-by-side previews (original | garment pixels only | palette swatches) to runs/mask_preview/.
Usage: .venv-aws/Scripts/python.exe tests/preview_masks.py [N images per folder]
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from _common import PIPELINE_DIR, PROJECT_ROOT, ensure_inside_pipeline  # noqa: E402

os.environ.setdefault("MODEL_PATH", str(PIPELINE_DIR / "models" / "segformer_b2_clothes.onnx"))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from pipeline import image_colors as ic  # noqa: E402
from pipeline.social import canonical_colors  # noqa: E402

FOLDERS = [
    PROJECT_ROOT / "X_Original_Data" / "X_Image_Data" / "Gucci" / "images",
    PROJECT_ROOT / "Instagram_Original_Data" / "Instagram_Cleaned_Data" / "Dior_cleaned" / "images",
    PROJECT_ROOT / "Instagram_Original_Data" / "Instagram_Cleaned_Data" / "Vogue Runway_cleaned" / "images",
]
OUT_DIR = ensure_inside_pipeline(PIPELINE_DIR / "runs" / "mask_preview")


def preview(path: Path, lexicon: ic.LexiconLab) -> str:
    image = ic.load_image(path.read_bytes())
    pixels, coverage, labels = ic.garment_pixels(image)
    mask = ic.gm.garment_mask(ic.gm.label_map(image))
    arr = np.asarray(image).copy()
    arr[~mask] = (arr[~mask] * 0.15 + 255 * 0.85).astype(np.uint8)
    w, h = image.size
    canvas = Image.new("RGB", (w * 2 + 160, h), "white")
    canvas.paste(image, (0, 0))
    canvas.paste(Image.fromarray(arr), (w, 0))
    draw = ImageDraw.Draw(canvas)
    names = []
    if len(pixels) >= ic.MIN_GARMENT_PIXELS:
        for i, item in enumerate(ic.named_palette(pixels, lexicon)):
            color, prop = item["color"], item["proportion"]
            rgb = tuple(int(v) for v in ic.lab_to_srgb(item["center"][None, :])[0])
            draw.rectangle([w * 2 + 10, 10 + i * 60, w * 2 + 60, 60 + i * 60], fill=rgb, outline="black")
            draw.text((w * 2 + 66, 25 + i * 60), f"{color['color_id']}\n{prop:.0%}", fill="black")
            names.append(f"{color['color_id']} {prop:.0%}")
    canvas.save(OUT_DIR / f"{path.stem}.jpg", quality=85)
    return f"{path.name}: coverage {coverage:.0%} [{labels}] -> {', '.join(names) or 'NO GARMENT'}"


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lexicon = ic.LexiconLab(canonical_colors())
    for folder in FOLDERS:
        for path in sorted(folder.glob("*.jpg"))[:n]:
            print(preview(path, lexicon))
    print(f"previews in {OUT_DIR}")


if __name__ == "__main__":
    main()
