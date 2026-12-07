"""Offline checks (no AWS calls). Run: .venv-aws/Scripts/python.exe tests/test_offline.py

1. CIELAB conversion: known values and sRGB -> Lab -> sRGB round trip; CIEDE2000 against Sharma et al. (2005).
2. Garment pipeline on a real local image: segmentation, palette, lexicon naming (deterministic, merged colors).
3. Posts serialization round trip: upload_inputs.serialize_posts -> text_colors.read_posts gives the same
   (post_id, color_id) mentions as running extract() on the locally loaded posts.
"""
from __future__ import annotations

import gzip
import io
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from _common import PIPELINE_DIR, PROJECT_ROOT  # noqa: E402

os.environ.setdefault("MODEL_PATH", str(PIPELINE_DIR / "models" / "segformer_b2_clothes.onnx"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import social_sources as ss  # noqa: E402
from extract_social_colors import extract  # noqa: E402
from pipeline import color_names, colorspace, image_colors, text_colors  # noqa: E402
from pipeline.social import canonical_colors, matcher  # noqa: E402
from upload_inputs import serialize_posts  # noqa: E402

# (lab1, lab2, expected dE00) from Sharma, Wu & Dalal (2005) test data.
CIEDE2000_CASES = [
    ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
    ((50.0, 3.1571, -77.2803), (50.0, 0.0, -82.7485), 2.8615),
    ((50.0, 2.5, 0.0), (73.0, 25.0, -18.0), 27.1492),
    ((50.0, 2.5, 0.0), (50.0, 0.0, -2.5), 4.3065),
    ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
    ((22.7233, 20.0904, -46.6940), (23.0331, 14.9730, -42.5619), 2.0373),
    ((2.0776, 0.0795, -1.1350), (0.9033, -0.0636, -0.5514), 0.9082),
]


def check_colorspace() -> None:
    lab = colorspace.srgb_to_lab(np.array([[255, 255, 255], [0, 0, 0], [255, 0, 0]], dtype=np.uint8))
    assert np.allclose(lab[0], [100, 0, 0], atol=0.05), lab[0]
    assert np.allclose(lab[1], [0, 0, 0], atol=0.05), lab[1]
    assert np.allclose(lab[2], [53.24, 80.09, 67.20], atol=0.05), lab[2]
    rgb = np.random.default_rng(0).integers(0, 256, size=(2000, 3), dtype=np.uint8)
    back = colorspace.lab_to_srgb(colorspace.srgb_to_lab(rgb))
    assert np.abs(back.astype(int) - rgb.astype(int)).max() <= 1
    for lab1, lab2, want in CIEDE2000_CASES:
        got = float(colorspace.ciede2000(np.array(lab1), np.array([lab2]))[0])
        assert abs(got - want) < 1e-4, (lab1, lab2, got, want)
    print("[ok] colorspace + CIEDE2000")


COLOR_NAME_CASES = {
    "#000000": "black", "#1a1919": "black", "#3a3736": "very dark gray", "#808080": "gray", "#ffffff": "white",
    "#ecdcd0": "off-white", "#1f2a44": "navy", "#800020": "burgundy", "#8b4513": "brown", "#7c6c62": "grayish brown",
    "#d9c3a5": "beige", "#c3b091": "tan", "#808000": "olive", "#e1ad01": "mustard", "#ff7f50": "coral",
    "#ffc0cb": "pink", "#ff69b4": "pink", "#b57edc": "lavender", "#dc143c": "red", "#b7410e": "rust",
    "#ffa500": "orange", "#008000": "green", "#008080": "teal", "#87ceeb": "light blue", "#0047ab": "dark blue",
    "#5d7a9c": "blue", "#800080": "dark purple",
}


def check_color_names() -> None:
    for hex_code, want in COLOR_NAME_CASES.items():
        lab = colorspace.srgb_to_lab(np.array([colorspace.hex_to_rgb(hex_code)], dtype=np.uint8))[0]
        got = color_names.describe_lab(*lab)
        assert got == want, (hex_code, got, want)
    print(f"[ok] descriptive color names: {len(COLOR_NAME_CASES)} reference colors")


def check_garment_palette() -> None:
    sample = next((PROJECT_ROOT / "X_Original_Data" / "X_Image_Data" / "Gucci" / "images").glob("*.jpg"))
    image = image_colors.load_image(sample.read_bytes())
    pixels, coverage, labels = image_colors.garment_pixels(image)
    assert 0 < coverage < 1 and len(pixels) >= image_colors.MIN_GARMENT_PIXELS, (coverage, len(pixels))
    lex = image_colors.LexiconLab(canonical_colors())
    pal = image_colors.named_palette(pixels, lex)
    ids = [p["color"]["color_id"] for p in pal]
    assert len(ids) == len(set(ids)), "merged palette must not repeat a color"
    assert abs(sum(p["proportion"] for p in pal) - 1) < 1e-9
    again = [p["color"]["color_id"] for p in image_colors.named_palette(pixels, lex)]
    assert ids == again, "palette must be deterministic"
    print(f"[ok] garment palette {sample.name}: coverage {coverage:.0%} [{labels}] -> "
          + ", ".join(f"{p['color']['color_id']} {p['proportion']:.0%}" for p in pal))


def check_refined_garment_features() -> None:
    sample = next((PROJECT_ROOT / "outputs" / "2024" / "Spring" / "Acne Studios - RTW - 2024" / "images").glob("*.jpg"))
    image = image_colors.load_image(sample.read_bytes())
    lex = image_colors.LexiconLab(canonical_colors())
    colors, clusters, meta = image_colors.extract_garment_palette(image, lex)
    assert 0 <= meta["interior_coverage"] <= meta["coverage"] <= 1
    assert 1 <= meta["components"]
    assert 3 <= meta["adaptive_k"] <= image_colors.K
    assert meta["color_confidence"] in {"high", "moderate", "low"}
    assert isinstance(meta["color_quality_flag"], str) and meta["color_quality_flag"]
    assert abs(sum(float(p) for _, p in clusters) - 1) < 1e-6 if clusters else True
    print(f"[ok] refined garment features: {sample.name}, k={meta['adaptive_k']}, "
          f"coverage={meta['coverage']:.0%}, confidence={meta['color_confidence']}")


def check_posts_round_trip(platform: str, brand: str) -> None:
    posts, _ = ss.load_posts(platform, brand)
    posts = posts[posts["season_window"].isin(["SS2025", "SS2026"])].reset_index(drop=True)
    data = gzip.compress(serialize_posts(posts).to_csv(index=False).encode("utf-8"))

    original_read_csv = text_colors.s3io.read_csv
    text_colors.s3io.read_csv = lambda key, **kw: pd.read_csv(io.BytesIO(gzip.decompress(data)),
                                                              encoding="utf-8-sig", **kw)
    try:
        reread = text_colors.read_posts(platform, brand)
    finally:
        text_colors.s3io.read_csv = original_read_csv

    m = matcher()
    local, _, _ = extract(posts, m, "local")
    cloud, _, _ = extract(reread, m, "cloud")
    a = set(zip(local["post_id"], local["color_id"]))
    b = set(zip(cloud["post_id"], cloud["color_id"]))
    assert a == b, f"{platform}/{brand}: {len(a - b)} only local, {len(b - a)} only cloud"
    assert local["mention_count"].sum() == cloud["mention_count"].sum()
    print(f"[ok] posts round trip {platform}/{brand}: {len(posts)} posts, {len(a)} post x color pairs identical")


if __name__ == "__main__":
    check_colorspace()
    check_color_names()
    check_garment_palette()
    check_refined_garment_features()
    check_posts_round_trip("x", "Gucci")
    check_posts_round_trip("instagram", "Burberry")
    print("ALL PASSED")
