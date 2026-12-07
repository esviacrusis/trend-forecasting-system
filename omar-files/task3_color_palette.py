import argparse

import cv2
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.cluster import KMeans

from workbook_store import CVWorkbookStore


def hex_to_rgb(hex_color: str):
    hex_color = str(hex_color).strip().lstrip("#")
    if len(hex_color) != 6:
        raise ValueError(f"Invalid hex color: {hex_color}")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*[int(np.clip(c, 0, 255)) for c in rgb])


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    return df


def load_lexicon(path: str) -> pd.DataFrame:
    required = {"color_id", "name", "hex"}

    if path.lower().endswith(".xlsx"):
        xl = pd.ExcelFile(path)
        chosen = None

        for sheet_name in xl.sheet_names:
            candidate = pd.read_excel(path, sheet_name=sheet_name)
            candidate = _normalize_columns(candidate)

            if required.issubset(set(candidate.columns)):
                chosen = candidate
                print(f"Using lexicon sheet: {sheet_name}")
                break

        if chosen is None:
            raise ValueError(
                f"No sheet in {path} contains required columns: {sorted(required)}"
            )

        lex = chosen
    else:
        lex = pd.read_csv(path)
        lex = _normalize_columns(lex)

    missing = required - set(lex.columns)
    if missing:
        raise ValueError(f"Lexicon missing columns: {sorted(missing)}")

    # Drop completely empty rows
    lex = lex.dropna(subset=["color_id", "name", "hex"]).copy()

    lab_rows = []
    for _, row in lex.iterrows():
        rgb = np.uint8([[hex_to_rgb(row["hex"])]])
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[0][0]
        lab_rows.append(
            {
                "color_id": row["color_id"],
                "name": row["name"],
                "hex": row["hex"],
                "L": float(lab[0]),
                "a": float(lab[1]),
                "b": float(lab[2]),
            }
        )

    out = pd.DataFrame(lab_rows)
    return out


def nearest_lexicon_color(lab_centroid, lexicon_df: pd.DataFrame):
    diffs = lexicon_df[["L", "a", "b"]].to_numpy(dtype=float) - np.array(lab_centroid, dtype=float)
    dists = np.linalg.norm(diffs, axis=1)
    idx = int(np.argmin(dists))
    return lexicon_df.iloc[idx].to_dict(), float(dists[idx])


def extract_palette_lab(image_bgr: np.ndarray, mask: np.ndarray, k: int = 5, max_pixels: int = 5000):
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    image_lab = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2LAB)

    pixels = image_lab[mask > 0]

    if len(pixels) == 0:
        return []

    if len(pixels) > max_pixels:
        step = max(1, len(pixels) // max_pixels)
        pixels = pixels[::step]
        if len(pixels) > max_pixels:
            pixels = pixels[:max_pixels]

    k = min(k, len(pixels))
    if k <= 0:
        return []

    kmeans = KMeans(n_clusters=k, n_init=5, random_state=42)
    labels = kmeans.fit_predict(pixels)
    centers = kmeans.cluster_centers_

    palette = []
    total = len(labels)

    for i in range(k):
        count = int(np.sum(labels == i))
        proportion = count / total if total else 0.0
        centroid_lab = centers[i]

        centroid_lab_img = np.uint8([[centroid_lab]])
        centroid_rgb = cv2.cvtColor(centroid_lab_img, cv2.COLOR_LAB2RGB)[0][0]

        palette.append(
            {
                "centroid_l": float(centroid_lab[0]),
                "centroid_a": float(centroid_lab[1]),
                "centroid_b": float(centroid_lab[2]),
                "hex_code": rgb_to_hex(centroid_rgb),
                "proportion": float(proportion),
            }
        )

    palette = sorted(palette, key=lambda x: x["proportion"], reverse=True)
    for idx, row in enumerate(palette, start=1):
        row["color_rank"] = idx

    return palette


def main(workbook_xlsx: str, lexicon_csv: str, k: int = 5, limit: int | None = None):
    store = CVWorkbookStore(workbook_xlsx)
    lexicon_df = load_lexicon(lexicon_csv)
    print("Lexicon columns:", list(lexicon_df.columns))

    rows = store.get_rows_for_palette(limit=limit)

    for _, row in rows.iterrows():
        post_id = str(row["post_id"])
        try:
            pil_img = Image.open(row["image_local_path"]).convert("RGB")
            pil_img.thumbnail((800, 800))
            image = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

            mask = cv2.imread(row["mask_local_path"], cv2.IMREAD_GRAYSCALE)
            if mask is None:
                raise ValueError("Failed to load mask")

            if mask.shape[:2] != image.shape[:2]:
                mask = cv2.resize(mask, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)

            palette = extract_palette_lab(image, mask, k=k)
            if not palette:
                print(f"[SKIP] {post_id}: no masked pixels")
                continue

            out_rows = []
            for item in palette:
                nearest, dist = nearest_lexicon_color(
                    [item["centroid_l"], item["centroid_a"], item["centroid_b"]],
                    lexicon_df,
                )
                out_rows.append(
                    {
                        "color_rank": item["color_rank"],
                        "color_name": nearest["name"],
                        "color_id": nearest["color_id"],
                        "hex_code": item["hex_code"],
                        "centroid_l": item["centroid_l"],
                        "centroid_a": item["centroid_a"],
                        "centroid_b": item["centroid_b"],
                        "proportion": item["proportion"],
                        "extraction_quality_score": 1.0 / (1.0 + dist),
                    }
                )

            store.replace_palette_rows(post_id, out_rows)
            print(f"[OK] {post_id}: {len(out_rows)} colors")

        except Exception as exc:
            print(f"[ERR] {post_id}: {exc}")

    store.log_run("task3_color_palette_complete", processed_rows=len(rows), k=k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook-xlsx", required=True, help="Path to working CV workbook")
    parser.add_argument("--lexicon-csv", required=True, help="Path to color lexicon CSV or XLSX")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    main(args.workbook_xlsx, args.lexicon_csv, args.k, args.limit)