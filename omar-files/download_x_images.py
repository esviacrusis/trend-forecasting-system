"""Download apparel-only images for the X/Twitter tweets listed in a brand's media CSV.

Per media row (built by build_x_media.py):
  native -> the attached photo / video thumbnail from pbs.twimg.com at original size
  link   -> the article page's og:image (twitter:image as backup); X's link-card image when the
            page is blocked, disallowed by robots.txt, has no image, or fails
  card   -> X's link-card image
Each image is classified in memory with CLIP (classify_apparel_images.ApparelClassifier) and only
apparel images are saved. Every outcome goes to image_download_manifest.csv, so a rerun resumes
where the last one stopped and retries only failures: download_failed (network/server errors) and
site_blocked (a site refused us with 401/403 or served a bot-check page; after a few such answers
the site is skipped for the rest of the run).

Layout (mirrors Instagram_Cleaned_Data/<Brand>_cleaned/):
    X_Original_Data/X_Image_Data/<Brand>/
        <Brand> - x_media_SS2025_SS2026.csv
        images/<tweet_id>_<NN>.jpg
        image_download_manifest.csv
        <Brand> - x_media_apparel_only_SS2025_SS2026.csv

Usage:
    python download_x_images.py --brand Dior --limit 20
    python download_x_images.py --brand "Elle Magazine"
"""
import argparse
import csv
import html
import io
import re
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
from PIL import Image

import build_x_media as media_builder

ROOT = media_builder.ROOT
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/129.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}
MANIFEST_COLUMNS = [
    'tweet_id', 'scraped_account', 'media_index', 'media_kind', 'source', 'source_used', 'page_url',
    'image_url', 'status', 'http_status', 'local_path', 'width', 'height', 'bytes',
    'apparel_score', 'top_non_apparel', 'downloaded_at_utc', 'error',
]
# Final outcomes. download_failed (network/server error) and site_blocked (the site refused us or
# served a bot-check page) are retried on the next run.
DONE_STATUSES = {'downloaded', 'skipped_non_apparel', 'skipped_too_small', 'no_image'}
RETRY_STATUSES = {'download_failed', 'site_blocked'}
MIN_IMAGE_SIDE = 150
MAX_IMAGE_BYTES = 30 * 1024 * 1024
MAX_PAGE_BYTES = 2 * 1024 * 1024
BLOCK_STATUSES = {401, 403}      # 429 is a temporary rate limit and counts as a plain failure
GONE_PAGE_STATUSES = {404, 410}  # the article no longer exists: final
BLOCK_AFTER = 3                  # block responses / bot-check pages before a site is skipped for the run
STOP_AFTER_FAILED_TWEETS = 15    # consecutive tweets with download_failed only -> network down
# A real article page is tens of KB; bot-check interstitials are tiny or name the challenge.
CHALLENGE_MAX_BYTES = 15_000
CHALLENGE_MARKERS = re.compile(r'captcha|challenge|cf-chl|just a moment|access denied|are you a robot', re.I)
OG_KEYS = ('og:image:secure_url', 'og:image', 'og:image:url', 'twitter:image', 'twitter:image:src')
META_TAG = re.compile(r'<meta\b[^>]*>', re.I)
META_ATTR = re.compile(r'([\w:-]+)\s*=\s*(["\'])(.*?)\2', re.S)
CLASSIFIER = None


class StopDownloading(Exception):
    pass


def host_of(url: str) -> str:
    return media_builder.link_host(url)


def long_path(p: Path) -> str:
    return '\\\\?\\' + str(p.resolve())


def original_size_url(url: str) -> str:
    """pbs.twimg.com serves the full-resolution file with name=orig."""
    parts = urlsplit(url)
    if parts.netloc != 'pbs.twimg.com':
        return url
    if parts.path.startswith('/card_img/'):
        query = dict(parse_qsl(parts.query))
        query['name'] = 'orig'
        return urlunsplit(parts._replace(query=urlencode(query)))
    m = re.match(r'^(.*)\.(jpg|jpeg|png|webp)$', parts.path, re.I)
    if not m:
        return url
    return f'{parts.scheme}://{parts.netloc}{m.group(1)}?format={m.group(2).lower()}&name=orig'


class DomainThrottle:
    """At most one request per interval to any single host, across all threads."""

    # X's own media CDN serves tweet images; publisher sites get the slower default, and
    # Hearst sites (which challenge fast crawlers) slower still.
    HOST_INTERVALS = {'pbs.twimg.com': 0.3, 'elle.com': 4.0, 'harpersbazaar.com': 4.0}

    def __init__(self, interval: float):
        self.interval = interval
        self._lock = threading.Lock()
        self._next = {}

    def wait(self, url: str):
        host = host_of(url)
        with self._lock:
            start = max(time.monotonic(), self._next.get(host, 0.0))
            self._next[host] = start + self.HOST_INTERVALS.get(host, self.interval)
        delay = start - time.monotonic()
        if delay > 0:
            time.sleep(delay)


class BlockedSites:
    def __init__(self):
        self._lock = threading.Lock()
        self._strikes = {}

    def record(self, url: str, status):
        """Count a block response (or a bot-check page, status 'challenge'); a normal response takes one
        strike back, so a site that lets only a few requests through still ends up skipped."""
        host = host_of(url)
        blocked = status in BLOCK_STATUSES or status == 'challenge'
        with self._lock:
            strikes = self._strikes.get(host, 0)
            if strikes < BLOCK_AFTER:
                self._strikes[host] = strikes + 1 if blocked else max(strikes - 1, 0)

    def is_blocked(self, url: str) -> bool:
        with self._lock:
            return self._strikes.get(host_of(url), 0) >= BLOCK_AFTER

    def blocked_hosts(self) -> list[str]:
        with self._lock:
            return sorted(h for h, n in self._strikes.items() if n >= BLOCK_AFTER)


class RobotsCache:
    """robots.txt per site (RFC 9309: 4xx -> allowed, 5xx/unreachable -> disallowed)."""

    def __init__(self, throttle: DomainThrottle):
        self.throttle = throttle
        self._lock = threading.Lock()
        self._parsers = {}

    def allowed(self, url: str) -> bool:
        parts = urlsplit(url)
        key = f'{parts.scheme}://{parts.netloc}'
        with self._lock:
            parser = self._parsers.get(key)
        if parser is None:
            parser = RobotFileParser()
            try:
                self.throttle.wait(key)
                resp = session().get(key + '/robots.txt', timeout=(10, 20))
                if resp.status_code >= 500:
                    parser.disallow_all = True
                elif resp.status_code >= 400:
                    parser.allow_all = True
                else:
                    parser.parse(resp.text.splitlines())
            except requests.RequestException:
                parser.disallow_all = True
            with self._lock:
                self._parsers.setdefault(key, parser)
        return parser.can_fetch(HEADERS['User-Agent'], url)


_local = threading.local()


def session() -> requests.Session:
    s = getattr(_local, 'session', None)
    if s is None:
        s = requests.Session()
        s.headers.update(HEADERS)
        _local.session = s
    return s


def read_capped(resp: requests.Response, cap: int) -> bytes | None:
    chunks, size = [], 0
    for chunk in resp.iter_content(256 * 1024):
        size += len(chunk)
        if size > cap:
            return None
        chunks.append(chunk)
    return b''.join(chunks)


def read_head(resp: requests.Response, cap: int) -> bytes:
    """First `cap` bytes of a page; og:image tags sit in <head>, so the rest is not needed."""
    chunks, size = [], 0
    for chunk in resp.iter_content(256 * 1024):
        chunks.append(chunk)
        size += len(chunk)
        if size >= cap:
            break
    return b''.join(chunks)[:cap]


def get_image(url: str, ctx) -> dict:
    ctx.throttle.wait(url)
    try:
        with session().get(url, timeout=(10, 60), stream=True) as resp:
            ctx.blocked.record(url, resp.status_code)
            if resp.status_code != 200:
                return {'http_status': resp.status_code, 'error': f'image HTTP {resp.status_code}',
                        'permanent': resp.status_code in GONE_PAGE_STATUSES}
            ctype = resp.headers.get('Content-Type', '')
            if not ctype.startswith('image/'):
                return {'http_status': 200, 'error': f'not an image ({ctype[:40]})', 'permanent': True}
            content = read_capped(resp, MAX_IMAGE_BYTES)
            if content is None:
                return {'http_status': 200, 'error': 'image larger than 30 MB', 'permanent': True}
            return {'http_status': 200, 'content': content}
    except requests.RequestException as exc:
        return {'http_status': '', 'error': f'image {type(exc).__name__}'}


def get_twimg(url: str, ctx) -> dict:
    requested = original_size_url(url)
    result = get_image(requested, ctx)
    if 'content' not in result and requested != url:
        requested, result = url, get_image(url, ctx)
    return {**result, 'image_url': requested}


def page_image_url(html_text: str, base_url: str) -> str:
    found = {}
    for tag in META_TAG.findall(html_text):
        attrs = {k.lower(): v for k, _, v in META_ATTR.findall(tag)}
        key = (attrs.get('property') or attrs.get('name') or '').lower()
        if key in OG_KEYS and attrs.get('content') and key not in found:
            found[key] = attrs['content']
    for key in OG_KEYS:
        if key in found:
            url = urljoin(base_url, html.unescape(found[key]).strip())
            if url.startswith(('http://', 'https://')):
                return url
    return ''


def looks_like_challenge(raw: bytes, text: str) -> bool:
    return len(raw) < CHALLENGE_MAX_BYTES or bool(CHALLENGE_MARKERS.search(text[:20_000]))


def find_page_image(page_url: str, ctx) -> dict:
    """{'image_url', 'final_page_url'} on success, else {'note', and 'blocked' or 'permanent'}."""
    if ctx.blocked.is_blocked(page_url):
        return {'note': f'site blocked this run ({host_of(page_url)})', 'blocked': True}
    if not ctx.robots.allowed(page_url):
        return {'note': 'robots.txt disallows page', 'permanent': True}
    ctx.throttle.wait(page_url)
    try:
        with session().get(page_url, timeout=(10, 30), stream=True) as resp:
            status = resp.status_code
            if status != 200:
                ctx.blocked.record(resp.url, status)
                return {'note': f'page HTTP {status}', 'http_status': status,
                        'blocked': status in BLOCK_STATUSES, 'permanent': status in GONE_PAGE_STATUSES}
            raw = read_head(resp, MAX_PAGE_BYTES)
            text = raw.decode(resp.encoding or 'utf-8', errors='replace')
            image_url = page_image_url(text, resp.url)
            if image_url:
                ctx.blocked.record(resp.url, status)
                return {'image_url': image_url, 'final_page_url': resp.url}
            if looks_like_challenge(raw, text):
                ctx.blocked.record(resp.url, 'challenge')
                return {'note': 'bot-check page instead of article', 'blocked': True}
            ctx.blocked.record(resp.url, status)
            return {'note': 'page has no og:image', 'permanent': True}
    except requests.RequestException as exc:
        return {'note': f'page {type(exc).__name__}'}


def resolve_row(row: dict, ctx) -> dict:
    """Network work for one media row (runs in a worker thread).

    A row that gets no image is final ('permanent') only when every attempt failed for a lasting
    reason (article gone, no og:image, image removed); 'blocked' marks it for a later retry.
    """
    if row['source'] in ('native', 'card'):
        result = get_twimg(row['source_url'], ctx)
        used = 'native' if row['source'] == 'native' else 'card_image'
        return {**result, 'source_used': used if 'content' in result else ''}

    notes, permanent, blocked = [], True, False
    page = find_page_image(row['page_url'], ctx)
    if 'image_url' in page:
        result = get_image(page['image_url'], ctx)
        if 'content' in result:
            return {**result, 'image_url': page['image_url'], 'source_used': 'og_image',
                    'page_url': page['final_page_url']}
        notes.append(result['error'])
        permanent &= result.get('permanent', False)
    else:
        notes.append(page['note'])
        permanent &= page.get('permanent', False)
        blocked = page.get('blocked', False)
    if row['source_url']:
        result = get_twimg(row['source_url'], ctx)
        if 'content' in result:
            return {**result, 'source_used': 'card_image', 'error': '; '.join(notes)}
        notes.append(result['error'])
        permanent &= result.get('permanent', False)
    return {'error': '; '.join(notes), 'permanent': permanent and not blocked, 'blocked': blocked,
            'http_status': page.get('http_status', '')}


def resolve_tweet(rows: list[dict], ctx) -> list[dict]:
    return [resolve_row(r, ctx) for r in rows]


def finalize(row: dict, result: dict, images_dir: Path) -> dict:
    """Decode, classify and save one image (main thread: the CLIP model is not shared)."""
    out = {
        'tweet_id': row['tweet_id'], 'scraped_account': row['scraped_account'],
        'media_index': row['media_index'], 'media_kind': row['media_kind'], 'source': row['source'],
        'source_used': result.get('source_used', ''), 'page_url': result.get('page_url', row['page_url']),
        'image_url': result.get('image_url', ''), 'http_status': result.get('http_status', ''),
        'downloaded_at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'error': result.get('error', ''),
    }
    if 'content' not in result:
        if result.get('blocked'):
            return {**out, 'status': 'site_blocked'}
        return {**out, 'status': 'no_image' if result.get('permanent') else 'download_failed'}
    try:
        image = Image.open(io.BytesIO(result['content']))
        image.load()
    except Exception as exc:
        return {**out, 'status': 'download_failed', 'error': f'unreadable image: {exc}'[:300]}
    width, height = image.size
    out.update(width=width, height=height)
    if min(width, height) < MIN_IMAGE_SIDE:
        return {**out, 'status': 'skipped_too_small'}
    verdict = CLASSIFIER.score(image)
    out.update(apparel_score=verdict['apparel_score'], top_non_apparel=verdict['top_non_apparel'])
    path = images_dir / f"{row['tweet_id']}_{int(row['media_index']):02d}.jpg"
    if not verdict['is_apparel']:
        if path.exists():
            path.unlink()
        return {**out, 'status': 'skipped_non_apparel'}
    if image.format == 'JPEG':
        path.write_bytes(result['content'])
    else:
        image.convert('RGB').save(path, 'JPEG', quality=95)
    return {**out, 'status': 'downloaded', 'local_path': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size}


def load_manifest(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=MANIFEST_COLUMNS)
    manifest = pd.read_csv(path, dtype=str, keep_default_na=False).reindex(columns=MANIFEST_COLUMNS)
    return manifest.drop_duplicates(['tweet_id', 'media_index'], keep='last')


def append_manifest(path: Path, rows: list[dict]):
    new = not path.exists()
    with open(long_path(path), 'a', newline='', encoding='utf-8-sig' if new else 'utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=MANIFEST_COLUMNS, extrasaction='ignore')
        if new:
            writer.writeheader()
        writer.writerows(rows)


def write_apparel_file(media_csv: Path, manifest_path: Path):
    manifest = load_manifest(manifest_path)
    kept = manifest[manifest['status'] == 'downloaded']
    media = pd.read_csv(media_csv, dtype=str, keep_default_na=False)
    out = media.merge(
        kept[['tweet_id', 'media_index', 'source_used', 'image_url', 'local_path', 'width', 'height', 'apparel_score']]
        .rename(columns={'width': 'image_width', 'height': 'image_height'}),
        on=['tweet_id', 'media_index'], how='inner')
    out_path = media_csv.with_name(media_csv.name.replace(' - x_media_', ' - x_media_apparel_only_'))
    media_builder.write_csv_atomic(out, out_path)
    classified = (manifest['apparel_score'] != '').sum()
    print(f'Apparel-only file: {out_path.name} | {len(out)} apparel images of {classified} classified')


class Context:
    def __init__(self, domain_interval: float):
        self.throttle = DomainThrottle(domain_interval)
        self.blocked = BlockedSites()
        self.robots = RobotsCache(self.throttle)


COMPLETE, PARTIAL, STOPPED = 'complete', 'partial', 'stopped'


def run(media_csv: Path, limit: int | None = None, workers: int = 6, domain_interval: float = 1.0) -> str:
    """Process every pending row of one brand.

    Returns COMPLETE (every row has a final outcome), PARTIAL (the run went through but some rows
    failed and will be retried next time) or STOPPED (aborted: network down, rate limit, Ctrl+C).
    """
    global CLASSIFIER
    brand_dir = media_csv.parent
    images_dir = brand_dir / 'images'
    manifest_path = brand_dir / 'image_download_manifest.csv'
    images_dir.mkdir(parents=True, exist_ok=True)

    media = pd.read_csv(media_csv, dtype=str, keep_default_na=False)
    manifest = load_manifest(manifest_path)
    done = set(zip(manifest.loc[manifest['status'].isin(DONE_STATUSES), 'tweet_id'],
                   manifest.loc[manifest['status'].isin(DONE_STATUSES), 'media_index']))
    pending = media[[(t, i) not in done for t, i in zip(media['tweet_id'], media['media_index'])]]
    tweets = [g.to_dict('records') for _, g in pending.groupby('tweet_id', sort=False)]
    left_for_later = max(len(tweets) - limit, 0) if limit else 0
    tweets = tweets[:len(tweets) - left_for_later]
    print(f'Input: {media_csv.name} | tweets to process: {len(tweets)} | images: {sum(map(len, tweets))} '
          f'| already done: {len(done)}', flush=True)
    if not tweets:
        write_apparel_file(media_csv, manifest_path)
        return COMPLETE
    if CLASSIFIER is None:
        from classify_apparel_images import ApparelClassifier
        CLASSIFIER = ApparelClassifier()

    ctx = Context(domain_interval)
    counts, failed_streak, number = {}, 0, 0
    outcome = STOPPED
    pool = ThreadPoolExecutor(max_workers=workers)
    queue = deque()
    source = iter(tweets)

    def submit_next():
        rows = next(source, None)
        if rows is not None:
            queue.append((rows, pool.submit(resolve_tweet, rows, ctx)))

    try:
        for _ in range(workers * 2):
            submit_next()
        while queue:
            rows, future = queue.popleft()
            results = [finalize(r, res, images_dir) for r, res in zip(rows, future.result())]
            append_manifest(manifest_path, results)
            submit_next()
            number += 1
            for r in results:
                counts[r['status']] = counts.get(r['status'], 0) + 1
            print(f"[{number}/{len(tweets)}] {rows[0]['tweet_id']}: " + ', '.join(
                f"{r['media_index']}={r['status']}" + (f"({r['source_used']})" if r['source_used'] else '')
                for r in results), flush=True)
            failed_streak = failed_streak + 1 if all(r['status'] == 'download_failed' for r in results) else 0
            if failed_streak >= STOP_AFTER_FAILED_TWEETS:
                raise StopDownloading(f'{failed_streak} tweets in a row failed (network down or rate-limited); '
                                      f'rerun later to resume.')
        retry_later = any(counts.get(s) for s in RETRY_STATUSES)
        outcome = PARTIAL if retry_later or left_for_later else COMPLETE
    except StopDownloading as exc:
        print(f'[STOP] {exc}', flush=True)
    except KeyboardInterrupt:
        print('[STOP] Interrupted by user.', flush=True)
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
        print(f'Status counts this run: {counts}', flush=True)
        if ctx.blocked.blocked_hosts():
            print(f'Sites that blocked page requests (card image used where available; the rest are '
                  f'site_blocked and retried next run): {", ".join(ctx.blocked.blocked_hosts())}')
        print(f'Manifest: {manifest_path}', flush=True)
        write_apparel_file(media_csv, manifest_path)
    return outcome


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--brand', required=True, help='Brand as in the compiled file prefix, e.g. "VogueRunway"')
    ap.add_argument('--seasons', nargs='+', default=list(media_builder.DEFAULT_SEASONS))
    ap.add_argument('--limit', type=int, default=None, help='Only process the first N pending tweets')
    ap.add_argument('--workers', type=int, default=6, help='Parallel network workers')
    ap.add_argument('--domain-interval', type=float, default=1.0, help='Minimum seconds between requests to one site')
    ap.add_argument('--rebuild-media', action='store_true', help='Rebuild the media CSV from the compiled file first')
    args = ap.parse_args()

    brand = media_builder.resolve_brand(args.brand)
    seasons = tuple(args.seasons)
    media_csv = media_builder.media_csv_path(brand, seasons)
    if args.rebuild_media or not media_csv.exists():
        media_builder.build(brand, seasons)
    run(media_csv, args.limit, args.workers, args.domain_interval)


if __name__ == '__main__':
    main()
