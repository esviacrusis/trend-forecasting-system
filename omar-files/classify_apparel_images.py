"""Zero-shot classify downloaded images as apparel vs non-apparel with CLIP (ViT-B-32, openai).

An image counts as apparel when clothing is visible (a person wearing an outfit, a runway look,
or a garment on its own), even if a bag or jewelry also appears. Product shots of beauty,
fragrance, bags, shoes, jewelry/watches, beauty close-ups and non-fashion scenes are non-apparel.

Usage:
    python classify_apparel_images.py --images-dir <folder> [--out <csv>]
"""
import argparse
from pathlib import Path

import open_clip
import pandas as pd
import torch
from PIL import Image

PROMPTS = {
    'apparel': [
        'a photo of a person wearing a fashionable outfit',
        'a full body photo of a model wearing clothes',
        'a runway look from a fashion show',
        'a photo of a woman wearing a dress',
        'a photo of a man wearing a suit or jacket',
        'a fashion editorial photo of a model in designer clothing',
        'a photo of a garment such as a dress, coat, jacket or skirt',
        'a celebrity wearing a designer outfit at an event',
    ],
    'beauty_makeup': [
        'a photo of lipstick or makeup products',
        'a close-up of a face showing makeup',
        'a photo of a skincare cream jar or serum bottle',
        'a photo of a makeup palette or foundation bottle',
    ],
    'fragrance': [
        'a photo of a perfume bottle',
        'a fragrance advertisement with a perfume bottle',
    ],
    'bag': [
        'a product photo of a handbag',
        'a close-up photo of a leather bag',
    ],
    'shoes': [
        'a product photo of shoes',
        'a close-up photo of sneakers or high heels',
    ],
    'jewelry_watch': [
        'a close-up photo of jewelry such as a necklace, ring or earrings',
        'a photo of a luxury watch',
    ],
    'other': [
        'a photo of a building, interior or landscape',
        'a bed, sofa or furniture covered in patterned fabric',
        'a hotel room or spa interior with no people',
        'patterned textile, cushions or tableware',
        'a photo of food or a dish',
        'a graphic with text or a logo',
        'a photo of an art installation or exhibition',
        'a photo of an athlete doing sport',
    ],
}
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.webp'}


def load_model():
    model, _, preprocess = open_clip.create_model_and_transforms('ViT-B-32', pretrained='openai')
    tokenizer = open_clip.get_tokenizer('ViT-B-32')
    model.eval()
    return model, preprocess, tokenizer


def text_features(model, tokenizer):
    labels, prompts = [], []
    for label, items in PROMPTS.items():
        labels += [label] * len(items)
        prompts += items
    with torch.no_grad():
        feats = model.encode_text(tokenizer(prompts))
    return labels, feats / feats.norm(dim=-1, keepdim=True)


class ApparelClassifier:
    def __init__(self, threshold: float = 0.5):
        self.threshold = threshold
        self.model, self.preprocess, tokenizer = load_model()
        self.labels, self.tfeats = text_features(self.model, tokenizer)

    def score(self, image: Image.Image) -> dict:
        with torch.no_grad():
            ifeat = self.model.encode_image(self.preprocess(image.convert('RGB')).unsqueeze(0))
            ifeat = ifeat / ifeat.norm(dim=-1, keepdim=True)
            probs = (100.0 * ifeat @ self.tfeats.T).softmax(dim=-1)[0]
        scores = {c: float(sum(probs[i] for i, l in enumerate(self.labels) if l == c)) for c in PROMPTS}
        return {
            'is_apparel': scores['apparel'] >= self.threshold,
            'apparel_score': round(scores['apparel'], 3),
            'top_non_apparel': max((c for c in PROMPTS if c != 'apparel'), key=scores.get),
        }


def classify(paths, model, preprocess, labels, tfeats, batch_size=32, threshold=0.5):
    rows = []
    categories = list(PROMPTS)
    for start in range(0, len(paths), batch_size):
        batch = paths[start:start + batch_size]
        images = torch.stack([preprocess(Image.open(p).convert('RGB')) for p in batch])
        with torch.no_grad():
            ifeats = model.encode_image(images)
            ifeats = ifeats / ifeats.norm(dim=-1, keepdim=True)
            probs = (100.0 * ifeats @ tfeats.T).softmax(dim=-1)
        for path, p in zip(batch, probs):
            scores = {c: float(sum(p[i] for i, l in enumerate(labels) if l == c)) for c in categories}
            top = max(scores, key=scores.get)
            non_apparel_top = max((c for c in categories if c != 'apparel'), key=scores.get)
            rows.append({
                'file': path.name,
                'is_apparel': scores['apparel'] >= threshold,
                'apparel_score': round(scores['apparel'], 3),
                'top_category': top,
                'top_non_apparel': non_apparel_top,
                **{f'score_{c}': round(s, 3) for c, s in scores.items()},
            })
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--images-dir', required=True)
    ap.add_argument('--out', default=None)
    ap.add_argument('--threshold', type=float, default=0.5, help='Minimum apparel score to keep an image')
    args = ap.parse_args()

    paths = sorted(p for p in Path(args.images_dir).iterdir() if p.suffix.lower() in IMAGE_EXTS)
    model, preprocess, tokenizer = load_model()
    labels, tfeats = text_features(model, tokenizer)
    result = classify(paths, model, preprocess, labels, tfeats, threshold=args.threshold)
    if args.out:
        result.to_csv(args.out, index=False, encoding='utf-8-sig')
    print(result[['file', 'is_apparel', 'apparel_score', 'top_category']].to_string(index=False))
    print(f"\nImages: {len(result)} | apparel: {int(result.is_apparel.sum())} | non-apparel: {int((~result.is_apparel).sum())}")


if __name__ == '__main__':
    main()
