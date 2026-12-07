import argparse
import csv
import io
import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from PIL import Image
from selenium.common.exceptions import TimeoutException, WebDriverException

from scrape_vogue_collections_from_excel import setup_driver

ROOT = Path(__file__).resolve().parent
CLEANED_DIR = ROOT / 'Instagram_original_Data' / 'Instagram_Cleaned_Data'
IMAGES_DIR = CLEANED_DIR / 'images'
MANIFEST_PATH = CLEANED_DIR / 'image_download_manifest.csv'

IMAGE_KINDS = {'image', 'carousel_image', 'carousel_video_cover', 'reel_cover'}
IG_APP_ID = '936619743392459'
HTTP_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0 Safari/537.36',
    'Referer': 'https://www.instagram.com/',
}
MANIFEST_COLUMNS = [
    'post_id', 'scraped_account', 'media_index', 'media_kind', 'slide_view_url',
    'status', 'local_path', 'width', 'height', 'bytes', 'apparel_score', 'top_non_apparel',
    'downloaded_at_utc', 'error',
]
DONE_STATUSES = {'downloaded', 'skipped_non_apparel'}
MAX_BROWSER_RESTARTS = 5
MAX_CONSECUTIVE_FAILED_POSTS = 5
CLASSIFIER = None
STOP_STATUSES = {401, 429}

FETCH_MEDIA_INFO_JS = """
const done = arguments[arguments.length - 1];
fetch('/api/v1/media/' + arguments[0] + '/info/', {
    credentials: 'include',
    headers: {'X-IG-App-ID': arguments[1], 'X-Requested-With': 'XMLHttpRequest'}
})
  .then(r => r.text().then(t => done({status: r.status, body: t})))
  .catch(e => done({status: 0, body: String(e)}));
"""


class StopScraping(Exception):
    pass


def wait_for_login(driver, wait_seconds: int):
    driver.get('https://www.instagram.com/')
    deadline = time.time() + wait_seconds
    announced = False
    while time.time() < deadline:
        if driver.get_cookie('sessionid'):
            print('Instagram session found.')
            return
        if not announced:
            print(f'Not logged in. Log in to Instagram in the opened Chrome window '
                  f'(waiting up to {wait_seconds // 60} minutes)...')
            announced = True
        time.sleep(5)
    raise StopScraping('Timed out waiting for Instagram login.')


def fetch_media_items(driver, post_id: str) -> list[dict]:
    result = driver.execute_async_script(FETCH_MEDIA_INFO_JS, post_id, IG_APP_ID)
    status, body = result.get('status'), result.get('body', '')
    if status in STOP_STATUSES or 'checkpoint_required' in body or 'login_required' in body:
        raise StopScraping(f'Instagram returned {status} for post {post_id}: {body[:200]}')
    if status != 200:
        raise ValueError(f'media info HTTP {status}: {body[:200]}')

    item = json.loads(body)['items'][0]
    slides = item.get('carousel_media') or [item]
    urls = []
    for slide in slides:
        candidates = slide.get('image_versions2', {}).get('candidates', [])
        best = max(candidates, key=lambda c: c.get('width', 0) * c.get('height', 0), default=None)
        urls.append(best['url'] if best else None)
    return urls


def fetch_image(url: str) -> tuple[bytes, Image.Image]:
    response = requests.get(url, headers=HTTP_HEADERS, timeout=30)
    response.raise_for_status()
    if not response.headers.get('content-type', '').startswith('image/'):
        raise ValueError(f"unexpected content-type {response.headers.get('content-type')}")
    image = Image.open(io.BytesIO(response.content))
    image.load()
    return response.content, image


def save_image(content: bytes, image: Image.Image, path: Path) -> int:
    if image.format != 'JPEG':
        image.convert('RGB').save(path, 'JPEG', quality=95)
    else:
        path.write_bytes(content)
    return path.stat().st_size


def load_media_rows(media_csv: Path, skip_accounts: set[str]) -> pd.DataFrame:
    media = pd.read_csv(media_csv, dtype=str)
    media = media[media['media_kind'].isin(IMAGE_KINDS)].copy()
    media['media_index'] = media['media_index'].astype(int)
    if skip_accounts:
        posts_csv = media_csv.with_name(media_csv.name.replace('instagram_media_', 'instagram_posts_cleaned_'))
        posts = pd.read_csv(posts_csv, dtype=str, usecols=['post_id', 'account_handle'])
        skip_ids = set(posts.loc[posts['account_handle'].str.lower().isin(skip_accounts), 'post_id'])
        media = media[~media['post_id'].isin(skip_ids)]
        print(f'Skipping {len(skip_ids)} posts from accounts: {", ".join(sorted(skip_accounts))}')
    return media


def load_manifest() -> pd.DataFrame:
    if not MANIFEST_PATH.exists():
        return pd.DataFrame(columns=MANIFEST_COLUMNS)
    manifest = pd.read_csv(MANIFEST_PATH, dtype=str).reindex(columns=MANIFEST_COLUMNS)
    manifest['media_index'] = manifest['media_index'].astype(int)
    return manifest.drop_duplicates(['post_id', 'media_index'], keep='last')


def load_done_keys(apparel_only: bool) -> set[tuple[str, int]]:
    manifest = load_manifest()
    done = manifest[manifest['status'].isin(DONE_STATUSES)]
    if apparel_only:
        done = done[done['apparel_score'].notna()]
    return set(zip(done['post_id'], done['media_index']))


def upgrade_manifest_header():
    """Rewrite a manifest written with an older column list so every row has MANIFEST_COLUMNS."""
    if not MANIFEST_PATH.exists():
        return
    with MANIFEST_PATH.open(encoding='utf-8-sig', newline='') as fh:
        rows = list(csv.reader(fh))
    if not rows or rows[0] == MANIFEST_COLUMNS:
        return
    old_header = rows[0]
    fixed = []
    for row in rows[1:]:
        header = MANIFEST_COLUMNS if len(row) == len(MANIFEST_COLUMNS) else old_header
        record = dict(zip(header, row))
        fixed.append([record.get(c, '') for c in MANIFEST_COLUMNS])
    with MANIFEST_PATH.open('w', encoding='utf-8-sig', newline='') as fh:
        writer = csv.writer(fh)
        writer.writerow(MANIFEST_COLUMNS)
        writer.writerows(fixed)


def append_manifest(rows: list[dict]):
    frame = pd.DataFrame(rows, columns=MANIFEST_COLUMNS)
    frame.to_csv(MANIFEST_PATH, mode='a', header=not MANIFEST_PATH.exists(),
                 index=False, encoding='utf-8-sig')


def process_post(driver, post_id: str, group: pd.DataFrame) -> list[dict]:
    first = group.iloc[0]
    try:
        driver.get(first['slide_view_url'])
    except TimeoutException:
        try:
            driver.execute_script('window.stop();')
        except TimeoutException:
            pass
    time.sleep(random.uniform(2.0, 3.5))

    now = datetime.now(timezone.utc).isoformat()
    base_rows = [{
        'post_id': post_id, 'scraped_account': row['scraped_account'],
        'media_index': row['media_index'], 'media_kind': row['media_kind'],
        'slide_view_url': row['slide_view_url'], 'downloaded_at_utc': now,
    } for _, row in group.iterrows()]

    try:
        urls = fetch_media_items(driver, post_id)
    except StopScraping:
        raise
    except Exception as exc:
        return [{**r, 'status': 'post_failed', 'error': str(exc)[:300]} for r in base_rows]

    account_dir = IMAGES_DIR
    account_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for row in base_rows:
        index = row['media_index']
        if index >= len(urls) or not urls[index]:
            results.append({**row, 'status': 'slide_missing',
                            'error': f'post now has {len(urls)} slides'})
            continue
        path = account_dir / f'{post_id}_{index:02d}.jpg'
        try:
            content, image = fetch_image(urls[index])
            width, height = image.size
            verdict = CLASSIFIER.score(image) if CLASSIFIER else {}
            extra = {k: verdict[k] for k in ('apparel_score', 'top_non_apparel') if k in verdict}
            if verdict and not verdict['is_apparel']:
                if path.exists():
                    path.unlink()
                results.append({**row, 'status': 'skipped_non_apparel', 'width': width, 'height': height, **extra})
            else:
                size = save_image(content, image, path)
                results.append({**row, 'status': 'downloaded', 'local_path': str(path.relative_to(ROOT)),
                                'width': width, 'height': height, 'bytes': size, **extra})
        except Exception as exc:
            results.append({**row, 'status': 'download_failed', 'error': str(exc)[:300]})
        time.sleep(random.uniform(0.3, 0.8))
    return results


def write_apparel_file(media_csv: Path):
    manifest = load_manifest()
    kept = manifest[(manifest['status'] == 'downloaded') & manifest['apparel_score'].notna()]
    media = pd.read_csv(media_csv, dtype=str)
    media = media[media['media_kind'].isin(IMAGE_KINDS)].copy()
    media['media_index'] = media['media_index'].astype(int)
    out = media.merge(kept[['post_id', 'media_index', 'local_path', 'width', 'height', 'apparel_score']]
                      .rename(columns={'width': 'image_width', 'height': 'image_height'}),
                      on=['post_id', 'media_index'], how='inner')
    out_path = media_csv.with_name(media_csv.name.replace('instagram_media_', 'instagram_media_apparel_only_'))
    out.to_csv(out_path, index=False, encoding='utf-8-sig')
    classified = manifest['apparel_score'].notna().sum()
    print(f'Apparel-only file: {out_path.name} | {len(out)} apparel images of {classified} classified')


def run(media_csv: Path, limit: int | None, delay_min: float, delay_max: float, login_wait_minutes: int,
        apparel_only: bool = False, skip_accounts: set[str] | None = None):
    global IMAGES_DIR, MANIFEST_PATH, CLASSIFIER
    IMAGES_DIR = media_csv.parent / 'images'
    MANIFEST_PATH = media_csv.parent / 'image_download_manifest.csv'
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    upgrade_manifest_header()
    media = load_media_rows(media_csv, skip_accounts or set())
    done = load_done_keys(apparel_only)
    media = media[[(p, i) not in done for p, i in zip(media['post_id'], media['media_index'])]]
    if limit:
        media = media[media['post_id'].isin(media['post_id'].drop_duplicates().head(limit))]
    posts = list(media.groupby('post_id', sort=False))
    print(f'Input: {media_csv.name} | posts to process: {len(posts)} | images: {len(media)} '
          f'| already done: {len(done)} | apparel filter: {"on" if apparel_only else "off"}')
    if not posts:
        if apparel_only:
            write_apparel_file(media_csv)
        return True
    if apparel_only:
        from classify_apparel_images import ApparelClassifier
        CLASSIFIER = ApparelClassifier()

    def start_driver():
        new_driver = setup_driver()
        new_driver.set_script_timeout(30)
        new_driver.set_page_load_timeout(90)
        return new_driver

    def quit_driver(old_driver):
        try:
            old_driver.quit()
        except Exception:
            pass

    driver = start_driver()
    counts = {}
    restarts = 0
    number = 0
    consecutive_failures = 0
    completed = False
    try:
        wait_for_login(driver, login_wait_minutes * 60)
        while number < len(posts):
            post_id, group = posts[number]
            try:
                rows = process_post(driver, post_id, group.sort_values('media_index'))
            except (WebDriverException, requests.exceptions.RequestException, ConnectionError) as exc:
                if restarts >= MAX_BROWSER_RESTARTS:
                    raise
                restarts += 1
                print(f'[RESTART {restarts}/{MAX_BROWSER_RESTARTS}] Browser stopped responding '
                      f'({type(exc).__name__}); restarting Chrome and retrying post {post_id}')
                quit_driver(driver)
                time.sleep(10)
                driver = start_driver()
                wait_for_login(driver, login_wait_minutes * 60)
                continue
            number += 1
            append_manifest(rows)
            consecutive_failures = consecutive_failures + 1 if all(r['status'] == 'post_failed' for r in rows) else 0
            if consecutive_failures >= MAX_CONSECUTIVE_FAILED_POSTS:
                raise StopScraping(f'{consecutive_failures} posts in a row failed (likely rate-limited); '
                                   f'wait a few hours and rerun to resume.')
            for r in rows:
                counts[r['status']] = counts.get(r['status'], 0) + 1
            print(f'[{number}/{len(posts)}] {post_id}: ' +
                  ', '.join(f"{r['media_index']}={r['status']}" for r in rows))
            time.sleep(random.uniform(delay_min, delay_max))
        completed = True
    except StopScraping as exc:
        print(f'[STOP] {exc}')
    except KeyboardInterrupt:
        print('[STOP] Interrupted by user.')
    except (WebDriverException, requests.exceptions.RequestException, ConnectionError) as exc:
        print(f'[STOP] Browser error after {restarts} restarts: {str(exc).splitlines()[0][:200]}')
    finally:
        quit_driver(driver)
        print(f'Status counts this run: {counts}')
        print(f'Manifest: {MANIFEST_PATH}')
        if apparel_only:
            write_apparel_file(media_csv)
    return completed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Download Instagram slide images listed in a cleaned media CSV using a logged-in Chrome profile.'
    )
    parser.add_argument('--brand', default=None,
                        help='Use "<Brand>_cleaned/<Brand> - instagram_media_SS2025_SS2026.csv"; omit for the combined media file')
    parser.add_argument('--media-csv', default=None, help='Explicit path to a media CSV')
    parser.add_argument('--limit', type=int, default=None, help='Only process the first N posts')
    parser.add_argument('--delay-min', type=float, default=4.0, help='Minimum seconds between posts')
    parser.add_argument('--delay-max', type=float, default=8.0, help='Maximum seconds between posts')
    parser.add_argument('--login-wait', type=int, default=15, help='Minutes to wait for a manual Instagram login')
    parser.add_argument('--apparel-only', action='store_true',
                        help='Classify each image in memory with CLIP and save only apparel images')
    parser.add_argument('--skip-accounts', default='',
                        help='Comma-separated account handles whose posts are skipped, e.g. diorbeauty')
    args = parser.parse_args()

    if args.media_csv:
        csv_path = Path(args.media_csv)
    elif args.brand:
        csv_path = CLEANED_DIR / f'{args.brand}_cleaned' / f'{args.brand} - instagram_media_SS2025_SS2026.csv'
    else:
        csv_path = CLEANED_DIR / 'instagram_media_SS2025_SS2026.csv'
    if not csv_path.exists():
        raise SystemExit(f'Media CSV not found: {csv_path}')
    skip = {a.strip().lower() for a in args.skip_accounts.split(',') if a.strip()}
    run(csv_path, args.limit, args.delay_min, args.delay_max, args.login_wait, args.apparel_only, skip)
