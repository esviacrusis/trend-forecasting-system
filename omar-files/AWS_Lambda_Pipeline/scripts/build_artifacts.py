"""Build the deployable artifacts under AWS_Lambda_Pipeline/build/.

build/app/    pipeline package + unchanged copies of the Social_Color_Extractions matcher modules and lexicon
build/layer/  python/ with Linux (manylinux x86_64, CPython 3.12) wheels for numpy, pandas, pillow, onnxruntime

The layer is rebuilt only when layer/requirements.txt changes (hash stamp in build/layer/.stamp).

Usage: python scripts/build_artifacts.py [--force-layer]
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys

from _common import PIPELINE_DIR, SOCIAL_SRC, SRC_DIR, ensure_inside_pipeline

BUILD_DIR = ensure_inside_pipeline(PIPELINE_DIR / "build")
APP_DIR = BUILD_DIR / "app"
LAYER_DIR = BUILD_DIR / "layer"
LAYER_REQUIREMENTS = PIPELINE_DIR / "layer" / "requirements.txt"
SOCIAL_FILES = ["color_text_matcher.py", "extract_social_colors.py", "social_sources.py",
                "color_terms.csv", "color_stop_phrases.csv"]
PRUNE_DIRS = {"__pycache__", "tests", "test"}
# The python3.12 Lambda runtime is Amazon Linux 2023 (glibc 2.34), so any wheel up to manylinux_2_34 runs.
LAMBDA_PLATFORMS = ["manylinux2014_x86_64", "manylinux_2_28_x86_64", "manylinux_2_34_x86_64"]


def build_app() -> None:
    if APP_DIR.exists():
        shutil.rmtree(APP_DIR)
    shutil.copytree(SRC_DIR / "pipeline", APP_DIR / "pipeline",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    social = APP_DIR / "social"
    social.mkdir(parents=True)
    for name in SOCIAL_FILES:
        shutil.copy2(SOCIAL_SRC / name, social / name)
    print(f"app   -> {APP_DIR} ({sum(1 for _ in APP_DIR.rglob('*') if _.is_file())} files)")


def build_layer(force: bool) -> None:
    stamp = LAYER_DIR / ".stamp"
    digest = hashlib.sha256(LAYER_REQUIREMENTS.read_bytes()).hexdigest()
    if not force and stamp.exists() and stamp.read_text() == digest:
        print(f"layer -> {LAYER_DIR} (up to date)")
        return
    if LAYER_DIR.exists():
        shutil.rmtree(LAYER_DIR)
    target = LAYER_DIR / "python"
    platforms = [arg for tag in LAMBDA_PLATFORMS for arg in ("--platform", tag)]
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--no-compile", *platforms,
                    "--implementation", "cp",
                    "--python-version", "3.12", "--only-binary=:all:",
                    "--target", str(target), "-r", str(LAYER_REQUIREMENTS)], check=True)
    for d in sorted(target.rglob("*"), reverse=True):
        if d.is_dir() and d.name in PRUNE_DIRS:
            shutil.rmtree(d, ignore_errors=True)
    size_mb = sum(f.stat().st_size for f in target.rglob("*") if f.is_file()) / 1e6
    if size_mb > 245:
        raise SystemExit(f"Layer is {size_mb:.0f} MB unzipped; Lambda allows 250 MB including the function.")
    stamp.write_text(digest)
    print(f"layer -> {LAYER_DIR} ({size_mb:.0f} MB unzipped)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force-layer", action="store_true")
    args = ap.parse_args()
    build_app()
    build_layer(args.force_layer)


if __name__ == "__main__":
    main()
