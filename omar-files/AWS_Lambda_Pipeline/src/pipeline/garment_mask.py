"""Garment segmentation with SegFormer-B2 fine-tuned on ATR human parsing (mattmdjaga/segformer_b2_clothes, ONNX).

Every pixel gets one of 18 labels; only garment labels are kept, so skin, hair, face and background never reach
the color step. Model license: NVIDIA SegFormer license (research / non-commercial use).

The ONNX file is loaded once per Lambda container: from MODEL_PATH if set (local tests), otherwise downloaded
from s3://$PIPELINE_BUCKET/$MODEL_KEY to /tmp.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

MODEL_ID = "mattmdjaga/segformer_b2_clothes"
DEFAULT_MODEL_KEY = "inputs/models/segformer_b2_clothes.onnx"
INPUT_SIZE = 512
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

LABELS = ["background", "hat", "hair", "sunglasses", "upper_clothes", "skirt", "pants", "dress", "belt",
          "left_shoe", "right_shoe", "face", "left_leg", "right_leg", "left_arm", "right_arm", "bag", "scarf"]
GARMENT_LABELS = ("upper_clothes", "skirt", "pants", "dress", "scarf")
GARMENT_IDS = np.array([LABELS.index(n) for n in GARMENT_LABELS])


@lru_cache(maxsize=1)
def session():
    import onnxruntime as ort

    path = os.environ.get("MODEL_PATH")
    if not path:
        from . import s3io
        path = "/tmp/segformer_b2_clothes.onnx"
        if not Path(path).exists():
            tmp = path + ".part"
            Path(tmp).write_bytes(s3io.read_bytes(os.environ.get("MODEL_KEY", DEFAULT_MODEL_KEY)))
            os.replace(tmp, path)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = int(os.environ.get("ORT_INTRA_OP_THREADS", "4"))
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(path, sess_options=opts, providers=["CPUExecutionProvider"])


def label_map(image: Image.Image) -> np.ndarray:
    """(H, W) int label per pixel of `image` (RGB), logits bilinearly upsampled to the image size."""
    x = np.asarray(image.resize((INPUT_SIZE, INPUT_SIZE), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    x = ((x - MEAN) / STD).transpose(2, 0, 1)[None]
    sess = session()
    logits = sess.run(None, {sess.get_inputs()[0].name: x})[0][0]  # (18, h, w)
    w, h = image.size
    up = np.stack([np.asarray(Image.fromarray(c).resize((w, h), Image.Resampling.BILINEAR)) for c in logits])
    return up.argmax(axis=0)


def _upsample_logits(output: np.ndarray, image: Image.Image) -> np.ndarray:
    """Upsample model logits to image size without retaining them after the call."""
    w, h = image.size
    return np.stack([
        np.asarray(Image.fromarray(channel).resize((w, h), Image.Resampling.BILINEAR))
        for channel in output
    ])


def _garment_probability(up_logits: np.ndarray) -> np.ndarray:
    """Per-pixel probability that the pixel belongs to one of the allowed garment labels."""
    shifted = up_logits - np.max(up_logits, axis=0, keepdims=True)
    probabilities = np.exp(shifted)
    probabilities /= np.sum(probabilities, axis=0, keepdims=True)
    return probabilities[GARMENT_IDS].sum(axis=0).astype(np.float32)


def label_map_with_confidence(image: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """Return the semantic label map and a 0..1 garment-probability map."""
    x = np.asarray(image.resize((INPUT_SIZE, INPUT_SIZE), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
    x = ((x - MEAN) / STD).transpose(2, 0, 1)[None]
    sess = session()
    logits = sess.run(None, {sess.get_inputs()[0].name: x})[0][0]
    up = _upsample_logits(logits, image)
    return up.argmax(axis=0), _garment_probability(up)


def label_maps(images: list[Image.Image]) -> list[np.ndarray]:
    """Run clothing segmentation for a batch of same-sized RGB images."""
    if not images:
        return []
    batch = np.stack([
        ((np.asarray(image.resize((INPUT_SIZE, INPUT_SIZE), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0 - MEAN) / STD).transpose(2, 0, 1)
        for image in images
    ], axis=0)
    logits = session().run(None, {session().get_inputs()[0].name: batch})[0]
    result = []
    for image, output in zip(images, logits):
        w, h = image.size
        up = np.stack([np.asarray(Image.fromarray(channel).resize((w, h), Image.Resampling.BILINEAR)) for channel in output])
        result.append(up.argmax(axis=0))
    return result


def label_maps_with_confidence(images: list[Image.Image]) -> list[tuple[np.ndarray, np.ndarray]]:
    """Batch version of :func:`label_map_with_confidence`."""
    if not images:
        return []
    batch = np.stack([
        ((np.asarray(image.resize((INPUT_SIZE, INPUT_SIZE), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0 - MEAN) / STD).transpose(2, 0, 1)
        for image in images
    ], axis=0)
    logits_batch = session().run(None, {session().get_inputs()[0].name: batch})[0]
    result = []
    for image, output in zip(images, logits_batch):
        up = _upsample_logits(output, image)
        result.append((up.argmax(axis=0), _garment_probability(up)))
    return result


def garment_mask(labels: np.ndarray) -> np.ndarray:
    return np.isin(labels, GARMENT_IDS)


def label_shares(labels: np.ndarray, ids=GARMENT_IDS) -> dict[str, float]:
    """Share of the whole image covered by each of `ids` (only labels present)."""
    total = labels.size
    counts = np.bincount(labels.ravel(), minlength=len(LABELS))
    return {LABELS[i]: round(counts[i] / total, 4) for i in ids if counts[i]}
