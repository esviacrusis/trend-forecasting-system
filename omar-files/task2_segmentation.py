import argparse
import os

import cv2
import numpy as np

from config import LOCAL_MASK_DIR, SEGMENTATION_MODEL_NAME
from workbook_store import CVWorkbookStore


def simple_garment_proxy_mask(image_bgr: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY_INV)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def quality_score_from_mask(mask: np.ndarray) -> float:
    nonzero = int(np.count_nonzero(mask))
    total = int(mask.shape[0] * mask.shape[1])
    return float(nonzero / total) if total else 0.0


def main(workbook_xlsx: str, limit: int | None = None):
    store = CVWorkbookStore(workbook_xlsx)
    rows = store.get_rows_for_segmentation(limit=limit)

    for _, row in rows.iterrows():
        post_id = str(row['post_id'])
        image_local_path = row['image_local_path']
        mask_local_path = os.path.join(LOCAL_MASK_DIR, f'{post_id}.png')

        try:
            image = cv2.imread(image_local_path)
            if image is None:
                raise ValueError(f'OpenCV failed to read image: {image_local_path}')

            mask = simple_garment_proxy_mask(image)
            cv2.imwrite(mask_local_path, mask)

            score = quality_score_from_mask(mask)
            store.update_mask_result(post_id, mask_local_path, SEGMENTATION_MODEL_NAME, score)
            print(f'[OK] {post_id} -> {mask_local_path}')
        except Exception as exc:
            print(f'[ERR] {post_id}: {exc}')

    store.log_run('task2_segmentation_complete', processed_rows=len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--workbook-xlsx', required=True, help='Path to working CV workbook')
    parser.add_argument('--limit', type=int, default=None)
    args = parser.parse_args()
    main(args.workbook_xlsx, args.limit)
