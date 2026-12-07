"""Lambda: garment colors of a batch of apparel images, each mapped to the nearest canonical lexicon color.

Event: {"run_id", "platform", "brand", "start", "count", "skip_existing": true}
Reads  inputs/images/<platform>/<brand>/_index.csv.gz rows [start, start + count) and their images.
Writes results/<run_id>/image_colors/<platform>/<brand>/part-<start>.csv.gz  one row per image x garment color
       results/<run_id>/image_status/<platform>/<brand>/part-<start>.csv.gz  one row per image:
         status ok | no_garment (garment pixels below the minimum; image not colored) | error
       results/<run_id>/image_clusters/<platform>/<brand>/part-<start>.csv.gz  one row per image x raw k-means
         cluster, before any lexicon naming or merging

Method: EXIF-orient, downscale to WORK_SIDE, segment with SegFormer-B2 clothes (garment_mask), keep only garment
pixels (upper clothes, skirt, pants, dress, scarf), k-means (K) in CIELAB on up to MAX_PIXELS of them,
nearest lexicon color by CIEDE2000; clusters naming the same color are merged. proportion is that color's share
of the garment pixels, so one image has at most K rows.
"""
from __future__ import annotations

import io

import numpy as np
import pandas as pd
from PIL import Image, ImageFilter, ImageOps

from . import garment_mask as gm
from . import layout, s3io
from .colorspace import ciede2000, hex_to_rgb, kmeans, lab_to_srgb, rgb_to_hex, srgb_to_lab
from .social import canonical_colors

K = 5
WORK_SIDE = 512
MAX_PIXELS = 5000
MIN_GARMENT_COVERAGE = 0.02
MIN_GARMENT_PIXELS = 1500
SEED = 42
METHOD = f"segformer_b2_clothes_garments_lab_kmeans_k{K}_side{WORK_SIDE}_ciede2000_merged_hueaware_prominence_v2"

RESULT_COLUMNS = [
    "run_id", "method", "platform", "brand", "post_id", "image_key", "created_at", "season_window",
    "apparel_score", "garment_coverage", "garment_labels", "color_rank", "color_id", "color_name",
    "color_family", "lexicon_hex", "centroid_hex", "centroid_l", "centroid_a", "centroid_b", "proportion",
    "delta_e", "garment_confidence", "prominence_score", "adaptive_k", "mask_component_count", "interior_coverage", "lighting_adjustment_strength",
    "segmentation_quality", "color_confidence", "color_quality_flag", "cool_pixel_share", "warm_pixel_share",
    "hue_consistency_flag", "review_required",
    "hue_aware_correction_applied", "hue_aware_correction_reason",
]
STATUS_COLUMNS = ["run_id", "method", "platform", "brand", "post_id", "image_key", "status", "garment_coverage",
                  "interior_coverage", "mask_component_count", "adaptive_k", "lighting_adjustment_strength", "garment_confidence",
                  "segmentation_quality", "color_confidence", "color_quality_flag", "cool_pixel_share",
                  "warm_pixel_share", "hue_consistency_flag", "review_required", "hue_aware_correction_applied",
                  "hue_aware_correction_reason", "garment_labels", "error"]
CLUSTER_COLUMNS = ["run_id", "method", "platform", "brand", "post_id", "image_key", "created_at", "season_window",
                   "garment_coverage", "garment_labels", "cluster_rank", "hex", "lab_l", "lab_a", "lab_b",
                   "chroma", "hue_deg", "proportion"]


def load_image(data: bytes) -> Image.Image:
    with Image.open(io.BytesIO(data)) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((WORK_SIDE, WORK_SIDE), Image.Resampling.LANCZOS)
        return im


def garment_pixels(image: Image.Image) -> tuple[np.ndarray, float, str]:
    """(garment RGB pixels (N, 3), garment coverage of the image, 'label:share;...')."""
    labels = gm.label_map(image)
    mask = gm.garment_mask(labels)
    shares = gm.label_shares(labels)
    pixels = np.asarray(image, dtype=np.uint8)[mask]
    return pixels, float(mask.mean()), ";".join(f"{k}:{v}" for k, v in shares.items())


def _connected_components(mask: np.ndarray, min_size: int = 25) -> tuple[np.ndarray, int]:
    """Keep meaningful 8-connected mask components without adding a CV dependency."""
    mask = np.asarray(mask, dtype=bool)
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = np.zeros_like(mask, dtype=bool)
    components = 0
    for y, x in zip(*np.where(mask & ~seen)):
        if seen[y, x]:
            continue
        components += 1
        stack = [(int(y), int(x))]
        seen[y, x] = True
        members = []
        while stack:
            cy, cx = stack.pop()
            members.append((cy, cx))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if not (dy or dx):
                        continue
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        if len(members) >= min_size:
            yy, xx = zip(*members)
            out[np.asarray(yy), np.asarray(xx)] = True
    return out, components


def refine_garment_mask(labels: np.ndarray, min_component_fraction: float = 0.002) -> tuple[np.ndarray, int]:
    """Remove tiny segmentation islands and lightly erode boundaries to reduce leakage."""
    raw = gm.garment_mask(labels)
    min_size = max(25, int(raw.size * min_component_fraction))
    filtered, components = _connected_components(raw, min_size)
    if int(filtered.sum()) < max(MIN_GARMENT_PIXELS // 4, int(raw.sum() * 0.35)):
        filtered = raw
    binary = Image.fromarray((filtered.astype(np.uint8) * 255), mode="L")
    eroded = np.asarray(binary.filter(ImageFilter.MinFilter(3)), dtype=np.uint8) > 0
    if int(eroded.sum()) >= max(250, int(filtered.sum() * 0.45)):
        filtered = eroded
    return filtered, components


def conservative_lightness_normalize(rgb: np.ndarray) -> tuple[np.ndarray, float, bool]:
    """Apply only a small smooth lightness correction; hue and chroma are preserved."""
    rgb = np.asarray(rgb, dtype=np.uint8)
    lab = srgb_to_lab(rgb.reshape(-1, 3))
    l = lab[:, 0].reshape(rgb.shape[:2])
    if float(l.std()) < 4.0:
        return np.asarray(rgb, dtype=np.uint8), 0.0, False
    scaled = np.clip(l / 100 * 255, 0, 255).astype(np.uint8)
    smooth = np.asarray(Image.fromarray(scaled, mode="L").filter(ImageFilter.GaussianBlur(9)), dtype=np.float64) / 255 * 100
    delta = np.clip((float(np.median(smooth)) - smooth) * 0.10, -2.5, 2.5)
    strength = float(np.mean(np.abs(delta)))
    if strength < 0.20:
        return np.asarray(rgb, dtype=np.uint8), round(strength, 3), False
    adjusted = lab.copy()
    adjusted[:, 0] = np.clip(adjusted[:, 0] + delta.ravel(), 0, 100)
    return lab_to_srgb(adjusted).reshape(rgb.shape), round(strength, 3), True


def choose_k(pixels: np.ndarray) -> int:
    """Use fewer clusters for near-solid garments and more for visibly varied garments."""
    if len(pixels) < 200:
        return min(3, len(pixels))
    lab = srgb_to_lab(pixels)
    variation = float(np.mean(np.std(lab, axis=0)))
    cool_share = float((lab[:, 2] < -3).mean())
    hue_span = float(np.ptp(lab[:, 2]))
    if cool_share >= 0.02 or hue_span >= 15:
        return K
    return 3 if variation < 8 else 4 if variation < 18 else K


def detect_low_saturation_undertones(pixels: np.ndarray) -> list[tuple[np.ndarray, float, str]]:
    """Find spatially meaningful, low-saturation garment undertones without recoloring pixels.

    The returned centers are additional candidate shade centers. They are only used when a
    weak hue signal is present in at least 3% of garment pixels, which prevents lighting noise
    from becoming a false color.
    """
    rgb = np.asarray(pixels, dtype=np.float32)
    if len(rgb) < 100:
        return []
    spread = rgb.max(axis=1) - rgb.min(axis=1)
    low_sat = spread <= 58
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    tests = [
        ("blue undertone", low_sat & (b - r >= 7) & (b - g >= 2)),
        ("green undertone", low_sat & (g - r >= 6) & (g - b >= 1)),
        ("pink/red undertone", low_sat & (r - g >= 6) & (r - b >= 2)),
        ("yellow undertone", low_sat & (((r + g) / 2 - b >= 9)) & (np.abs(r - g) <= 34)),
        ("purple undertone", low_sat & (((r + b) / 2 - g >= 8)) & (np.abs(r - b) <= 70)),
        ("orange/brown undertone", low_sat & (r - g >= 8) & (g - b >= 6)),
    ]
    out = []
    for reason, mask in tests:
        share = float(mask.mean())
        if share < 0.03:
            continue
        center = srgb_to_lab(rgb[mask].astype(np.uint8)).mean(axis=0)
        out.append((center, share, reason))
    return out


def extract_garment_palette(image: Image.Image, lexicon: LexiconLab,
                            preloaded_labels: np.ndarray | None = None,
                            preloaded_confidence: np.ndarray | None = None) -> tuple[list[dict], list[tuple[np.ndarray, float]], dict]:
    """Refined garment-only extraction shared by Lambda, social, and Vogue exports."""
    if preloaded_labels is not None:
        labels = preloaded_labels
        confidence_map = preloaded_confidence
    else:
        labels, confidence_map = gm.label_map_with_confidence(image)
    mask, components = refine_garment_mask(labels)
    rgb = np.asarray(image, dtype=np.uint8)
    normalized, lightness_strength, normalized_applied = conservative_lightness_normalize(rgb)
    interior = mask
    garment_confidence = float(np.mean(confidence_map[interior])) if confidence_map is not None and interior.any() else 0.0
    pixels = normalized[interior]
    k = choose_k(pixels)
    clusters = []
    if len(pixels) >= MIN_GARMENT_PIXELS:
        pixel_lab = srgb_to_lab(pixels)
        cool_mask = (pixel_lab[:, 2] < -3) & (np.hypot(pixel_lab[:, 1], pixel_lab[:, 2]) >= 4)
        cool_share = float(cool_mask.mean())
        if 0.02 <= cool_share <= 0.40 and int((~cool_mask).sum()) >= MIN_GARMENT_PIXELS // 2:
            base_clusters = palette(pixels[~cool_mask], max(2, k - 1))
            clusters = [(center, float(prop) * (1.0 - cool_share)) for center, prop in base_clusters]
            cool_center = pixel_lab[cool_mask].mean(axis=0)
            clusters.append((cool_center, cool_share))
            clusters.sort(key=lambda item: -item[1])
        else:
            clusters = palette(pixels, k=k)
    undertones = detect_low_saturation_undertones(pixels) if len(pixels) >= MIN_GARMENT_PIXELS else []
    correction_reasons = []
    if undertones and clusters:
        additions = []
        for center, share, reason in undertones:
            if all(float(ciede2000(center, np.asarray(existing, dtype=np.float64)[None, :])[0]) >= 3.0
                   for existing, _ in clusters):
                additions.append((center, min(share, 0.12)))
                correction_reasons.append(reason)
        if additions:
            scale = max(0.0, 1.0 - sum(prop for _, prop in additions))
            clusters = [(center, prop * scale) for center, prop in clusters] + additions
            clusters.sort(key=lambda item: -item[1])
    colors = color_rows(pixels, lexicon, {}, clusters) if clusters else []
    for row in colors:
        row["garment_confidence"] = round(garment_confidence, 6)
        row["prominence_score"] = round(float(row["proportion"]) * garment_confidence, 6)
    coverage = float(mask.mean())
    interior_coverage = float(interior.mean())
    worst = max((float(c["delta_e"]) for c in colors), default=float("inf"))
    lab_pixels = srgb_to_lab(pixels) if len(pixels) else np.empty((0, 3))
    cool_share = float((lab_pixels[:, 2] < -3).mean()) if len(lab_pixels) else 0.0
    warm_share = float((lab_pixels[:, 2] > 8).mean()) if len(lab_pixels) else 0.0
    selected_families = {str(c["color"]["color_family"]) for c in named_palette(pixels, lexicon, clusters)} if clusters else set()
    hue_flag = "cool_accent_not_represented" if cool_share >= 0.02 and "Cool" not in selected_families else ""
    if not colors or coverage < MIN_GARMENT_COVERAGE:
        confidence, flag = "low", "insufficient refined garment pixels"
    elif coverage >= 0.08 and worst <= 8 and components <= 6:
        confidence, flag = "high", "adequate coverage and close canonical matches"
    elif coverage >= 0.03 and worst <= 15:
        confidence, flag = "moderate", "usable coverage with some approximate matches"
    else:
        confidence, flag = "low", "small garment region, mask complexity, or approximate matches"
    if hue_flag:
        confidence = "moderate" if confidence == "high" else confidence
        flag = f"{flag}; {hue_flag}"
    meta = {"labels": ";".join(f"{k}:{v}" for k, v in gm.label_shares(labels).items()),
            "coverage": round(coverage, 4), "interior_coverage": round(interior_coverage, 4),
            "components": components, "adaptive_k": k, "lighting_strength": lightness_strength,
            "lighting_applied": normalized_applied,
            "cool_pixel_share": round(cool_share, 4), "warm_pixel_share": round(warm_share, 4),
            "hue_consistency_flag": hue_flag,
            "hue_aware_correction_applied": bool(correction_reasons),
            "hue_aware_correction_reason": "; ".join(correction_reasons),
            "segmentation_quality": "high" if coverage >= MIN_GARMENT_COVERAGE and components <= 6 else "moderate",
            "garment_confidence": round(garment_confidence, 6),
            "color_confidence": confidence, "color_quality_flag": flag,
            "mask": mask, "labels_map": labels, "pixels": pixels}
    return colors, clusters, meta


def palette(pixels: np.ndarray, k: int | None = None) -> list[tuple[np.ndarray, float]]:
    """[(lab_center, proportion)] sorted by proportion, largest first."""
    rng = np.random.default_rng(SEED)
    if len(pixels) > MAX_PIXELS:
        pixels = pixels[rng.choice(len(pixels), MAX_PIXELS, replace=False)]
    centers, labels = kmeans(srgb_to_lab(pixels), k or K, rng)
    counts = np.bincount(labels, minlength=len(centers))
    order = np.argsort(-counts, kind="stable")
    return [(centers[i], counts[i] / counts.sum()) for i in order]


class LexiconLab:
    def __init__(self, colors: pd.DataFrame):
        self.colors = colors.reset_index(drop=True)
        rgb = np.array([hex_to_rgb(h) for h in self.colors["hex"]], dtype=np.uint8)
        self.lab = srgb_to_lab(rgb)

    def nearest(self, lab: np.ndarray) -> tuple[pd.Series, float]:
        dist = ciede2000(lab, self.lab)
        i = int(dist.argmin())
        return self.colors.iloc[i], float(dist[i])


def named_palette(pixels: np.ndarray, lexicon: LexiconLab,
                  clusters: list[tuple[np.ndarray, float]] | None = None) -> list[dict]:
    """Clusters (palette(pixels) unless given) mapped to lexicon colors; clusters landing on the same color are
    merged (proportions summed, centroid = proportion-weighted mean). Sorted by proportion, largest first."""
    merged: dict[str, dict] = {}
    for center, proportion in (palette(pixels) if clusters is None else clusters):
        color, dist = lexicon.nearest(center)
        m = merged.setdefault(color["color_id"], {"color": color, "proportion": 0.0, "lab_sum": np.zeros(3),
                                                  "dist_sum": 0.0})
        m["proportion"] += proportion
        m["lab_sum"] += proportion * center
        m["dist_sum"] += proportion * dist
    out = []
    for m in sorted(merged.values(), key=lambda v: -v["proportion"]):
        center = m["lab_sum"] / m["proportion"]
        out.append({"color": m["color"], "center": center, "proportion": m["proportion"],
                    "delta_e": m["dist_sum"] / m["proportion"]})
    return out


def cluster_rows(clusters: list[tuple[np.ndarray, float]], base: dict) -> list[dict]:
    rows = []
    for rank, (center, proportion) in enumerate(clusters, start=1):
        l, a, b = (float(v) for v in center)
        rows.append({
            **base, "cluster_rank": rank, "hex": rgb_to_hex(lab_to_srgb(center[None, :])[0]),
            "lab_l": round(l, 2), "lab_a": round(a, 2), "lab_b": round(b, 2),
            "chroma": round(float(np.hypot(a, b)), 2), "hue_deg": round(float(np.degrees(np.arctan2(b, a)) % 360), 1),
            "proportion": round(float(proportion), 4),
        })
    return rows


def color_rows(pixels: np.ndarray, lexicon: LexiconLab, base: dict,
               clusters: list[tuple[np.ndarray, float]] | None = None) -> list[dict]:
    rows = []
    for rank, item in enumerate(named_palette(pixels, lexicon, clusters), start=1):
        color, center = item["color"], item["center"]
        rows.append({
            **base, "color_rank": rank, "color_id": color["color_id"], "color_name": color["color_name"],
            "color_family": color["color_family"], "lexicon_hex": color["hex"],
            "centroid_hex": rgb_to_hex(lab_to_srgb(center[None, :])[0]),
            "centroid_l": round(float(center[0]), 2), "centroid_a": round(float(center[1]), 2),
            "centroid_b": round(float(center[2]), 2), "proportion": round(float(item["proportion"]), 4),
            "delta_e": round(float(item["delta_e"]), 2),
        })
    return rows


def handler(event, context=None):
    run_id, platform, brand = event["run_id"], event["platform"], event["brand"]
    start, count = int(event["start"]), int(event["count"])
    out_key = layout.image_result_key(run_id, platform, brand, start)
    if event.get("skip_existing", True) and s3io.exists(out_key):
        return {"status": "skipped", "key": out_key}

    index = s3io.read_csv(layout.image_index_key(platform, brand), dtype=str, keep_default_na=False)
    rows = index.iloc[start:start + count]
    lexicon = LexiconLab(canonical_colors())

    results, statuses, clusters_out = [], [], []
    for row in rows.itertuples(index=False):
        ident = {"run_id": run_id, "method": METHOD, "platform": platform, "brand": row.brand,
                 "post_id": row.post_id, "image_key": row.image_key}
        try:
            colors, clusters, meta = extract_garment_palette(load_image(s3io.read_bytes(row.image_key)), lexicon)
            coverage = meta["coverage"]
            labels = meta["labels"]
            status = "ok" if colors else "no_garment"
            if status == "ok":
                base = {**ident, "created_at": row.created_at, "season_window": row.season_window,
                        "apparel_score": row.apparel_score, "garment_coverage": coverage,
                        "interior_coverage": meta["interior_coverage"], "mask_component_count": meta["components"],
                        "adaptive_k": meta["adaptive_k"], "lighting_adjustment_strength": meta["lighting_strength"],
                        "segmentation_quality": meta["segmentation_quality"], "color_confidence": meta["color_confidence"],
                        "color_quality_flag": meta["color_quality_flag"], "cool_pixel_share": meta["cool_pixel_share"],
                        "warm_pixel_share": meta["warm_pixel_share"], "hue_consistency_flag": meta["hue_consistency_flag"],
                        "hue_aware_correction_applied": meta["hue_aware_correction_applied"],
                        "hue_aware_correction_reason": meta["hue_aware_correction_reason"],
                        "garment_confidence": meta["garment_confidence"],
                        "review_required": bool(meta["hue_consistency_flag"]) or meta["color_confidence"] == "low",
                        "garment_labels": labels}
                results += color_rows(meta["pixels"], lexicon, base, clusters)
                clusters_out += cluster_rows(clusters, {k: v for k, v in base.items() if k != "apparel_score"})
            statuses.append({**ident, "status": status, "garment_coverage": coverage,
                             "interior_coverage": meta["interior_coverage"], "mask_component_count": meta["components"],
                             "adaptive_k": meta["adaptive_k"], "lighting_adjustment_strength": meta["lighting_strength"],
                             "segmentation_quality": meta["segmentation_quality"], "color_confidence": meta["color_confidence"],
                             "color_quality_flag": meta["color_quality_flag"], "cool_pixel_share": meta["cool_pixel_share"],
                             "warm_pixel_share": meta["warm_pixel_share"], "hue_consistency_flag": meta["hue_consistency_flag"],
                             "hue_aware_correction_applied": meta["hue_aware_correction_applied"],
                             "hue_aware_correction_reason": meta["hue_aware_correction_reason"],
                             "garment_confidence": meta["garment_confidence"],
                             "review_required": bool(meta["hue_consistency_flag"]) or meta["color_confidence"] == "low",
                             "garment_labels": labels, "error": ""})
        except Exception as exc:  # one bad image must not fail the batch; it is recorded instead
            statuses.append({**ident, "status": "error", "garment_coverage": None, "garment_labels": "",
                             "interior_coverage": None, "mask_component_count": None, "adaptive_k": None,
                             "lighting_adjustment_strength": None, "segmentation_quality": "error",
                             "color_confidence": "low", "color_quality_flag": "extraction error", "cool_pixel_share": None,
                             "warm_pixel_share": None, "hue_consistency_flag": "extraction_error",
                             "hue_aware_correction_applied": False, "hue_aware_correction_reason": "",
                             "garment_confidence": None,
                             "review_required": True,
                             "error": f"{type(exc).__name__}: {exc}"})

    s3io.write_csv(pd.DataFrame(statuses, columns=STATUS_COLUMNS),
                   layout.image_status_key(run_id, platform, brand, start))
    s3io.write_csv(pd.DataFrame(clusters_out, columns=CLUSTER_COLUMNS),
                   layout.image_cluster_key(run_id, platform, brand, start))
    s3io.write_csv(pd.DataFrame(results, columns=RESULT_COLUMNS), out_key)
    counts = pd.Series([s["status"] for s in statuses]).value_counts().to_dict()
    return {"status": "ok", "key": out_key, "images": len(rows), "ok": counts.get("ok", 0),
            "no_garment": counts.get("no_garment", 0), "failed": counts.get("error", 0)}
