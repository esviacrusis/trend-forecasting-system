import argparse
import os

import numpy as np
import open_clip
import torch
from PIL import Image

from config import CLIP_MODEL_NAME, LOCAL_EMBEDDING_DIR
from workbook_store import CVWorkbookStore

# CPU only
DEVICE = 'cpu'

model, _, preprocess = open_clip.create_model_and_transforms(
    CLIP_MODEL_NAME,
    pretrained='openai'
)
model = model.to(DEVICE)
model.eval()


def generate_embedding(image_path: str) -> np.ndarray:
    image = preprocess(Image.open(image_path).convert('RGB')).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        embedding = model.encode_image(image)
    return embedding.cpu().numpy().astype('float32')


def main(workbook_xlsx: str, limit: int | None = None):
    store = CVWorkbookStore(workbook_xlsx)
    rows = store.get_rows_for_embeddings(limit=limit)

    for _, row in rows.iterrows():
        post_id = str(row['post_id'])
        local_npy = os.path.join(LOCAL_EMBEDDING_DIR, f'{post_id}.npy')
        try:
            emb = generate_embedding(row['image_local_path'])
            np.save(local_npy, emb)
            store.update_embedding_result(post_id, local_npy, CLIP_MODEL_NAME, int(emb.shape[-1]))
            print(f'[OK] {post_id} -> {local_npy}')
        except Exception as exc:
            print(f'[ERR] {post_id}: {exc}')

    store.log_run('task4_embeddings_complete', processed_rows=len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workbook-xlsx', required=True, help='Path to working CV workbook')
    parser.add_argument('--limit', type=int, default=None)
    args = parser.parse_args()
    main(args.workbook_xlsx, args.limit)
