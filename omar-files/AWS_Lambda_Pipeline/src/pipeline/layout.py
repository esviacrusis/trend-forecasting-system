"""S3 key layout of the pipeline bucket, shared by the Lambdas and the local driver scripts.

inputs/lexicon/<file>.csv                                   lexicon snapshot (reference copy)
inputs/posts/<platform>/<brand-slug>.csv.gz                 normalized posts, one row per post
inputs/images/<platform>/<brand-slug>/<file>.jpg            apparel-only images
inputs/images/<platform>/<brand-slug>/_index.csv.gz         one row per uploaded image
results/<run_id>/text_colors/<platform>/<brand-slug>/<name>.csv.gz
results/<run_id>/image_colors/<platform>/<brand-slug>/part-<start>.csv.gz
results/<run_id>/image_status/<platform>/<brand-slug>/part-<start>.csv.gz
results/<run_id>/image_clusters/<platform>/<brand-slug>/part-<start>.csv.gz   raw k-means clusters (no lexicon)
results/<run_id>/weekly/<name>.csv
results/<run_id>/seasonal/<name>.csv
results/<run_id>/exports/<name>.csv
inputs/models/<file>.onnx                                   model weights loaded by the image Lambda
"""
from __future__ import annotations

import re

PLATFORMS = ("instagram", "x")              # sources with posts (text)
IMAGE_PLATFORMS = PLATFORMS + ("vogue",)    # sources with images; vogue = runway looks (no posts, no dates)
WRITABLE_PREFIXES = ("inputs/", "results/", "tmp/")


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def lexicon_key(filename: str) -> str:
    return f"inputs/lexicon/{filename}"


def posts_key(platform: str, brand: str) -> str:
    return f"inputs/posts/{platform}/{slug(brand)}.csv.gz"


def image_prefix(platform: str, brand: str) -> str:
    return f"inputs/images/{platform}/{slug(brand)}/"


def image_index_key(platform: str, brand: str) -> str:
    return image_prefix(platform, brand) + "_index.csv.gz"


def run_prefix(run_id: str) -> str:
    return f"results/{run_id}/"


def text_result_key(run_id: str, platform: str, brand: str, name: str) -> str:
    return f"{run_prefix(run_id)}text_colors/{platform}/{slug(brand)}/{name}.csv.gz"


def image_result_key(run_id: str, platform: str, brand: str, start: int) -> str:
    return f"{run_prefix(run_id)}image_colors/{platform}/{slug(brand)}/part-{start:06d}.csv.gz"


def image_status_key(run_id: str, platform: str, brand: str, start: int) -> str:
    return f"{run_prefix(run_id)}image_status/{platform}/{slug(brand)}/part-{start:06d}.csv.gz"


def image_cluster_key(run_id: str, platform: str, brand: str, start: int) -> str:
    return f"{run_prefix(run_id)}image_clusters/{platform}/{slug(brand)}/part-{start:06d}.csv.gz"


def export_key(run_id: str, name: str) -> str:
    return f"{run_prefix(run_id)}exports/{name}.csv"


def weekly_key(run_id: str, name: str) -> str:
    return f"{run_prefix(run_id)}weekly/{name}.csv"


def seasonal_key(run_id: str, name: str) -> str:
    return f"{run_prefix(run_id)}seasonal/{name}.csv"
