"""Build the per-brand X media list (one row per candidate image) from the compiled X CSVs.

For every tweet in the selected seasons:
  - images attached to the tweet (photos, video/GIF thumbnails)  -> source 'native'
  - otherwise the first external article link                     -> source 'link'
    (the downloader takes the page's og:image and falls back to X's link-card image)
  - otherwise a link-card image on its own                        -> source 'card'
Replies to other accounts are left out unless --include-replies, the same rule the social
color steps use, so image flags line up with the tweets those steps score.

Output (mirrors Instagram_Cleaned_Data/<Brand>_cleaned/):
    X_Original_Data/X_Image_Data/<Brand>/<Brand> - x_media_SS2025_SS2026.csv

Usage:
    python build_x_media.py --brand Dior
    python build_x_media.py --all
"""
import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd

ROOT = Path(__file__).resolve().parent
X_DIR = ROOT / 'X_Original_Data'
COMPILED_DIR = X_DIR / 'X_Compiled_Data'
IMAGE_DATA_DIR = X_DIR / 'X_Image_Data'
DEFAULT_SEASONS = ('SS2025', 'SS2026')

# Pages behind a login wall or pointing back to X itself never yield a usable og:image.
SKIP_LINK_HOSTS = ('x.com', 'twitter.com', 't.co', 'instagram.com', 'facebook.com', 'threads.net', 'tiktok.com')

MEDIA_COLUMNS = [
    'tweet_id', 'scraped_account', 'author_username', 'tweet_url', 'created_at', 'season_window',
    'is_reply', 'is_quote', 'media_index', 'media_kind', 'source', 'source_url', 'page_url',
]


def compiled_files() -> dict[str, Path]:
    """Brand (file-name prefix, e.g. 'VogueRunway') -> compiled CSV."""
    return {p.name.split(' - ')[0]: p for p in sorted(COMPILED_DIR.glob('* - X - compiled - *.csv'))}


def resolve_brand(brand: str) -> str:
    files = compiled_files()
    match = next((b for b in files if b.lower() == brand.lower()), None)
    if match is None:
        raise SystemExit(f'No compiled X file for {brand!r}. Known brands: {", ".join(files)}')
    return match


def season_tag(seasons) -> str:
    return '_'.join(sorted(seasons))


def brand_dir(brand: str) -> Path:
    return IMAGE_DATA_DIR / brand


def media_csv_path(brand: str, seasons=DEFAULT_SEASONS) -> Path:
    return brand_dir(brand) / f'{brand} - x_media_{season_tag(seasons)}.csv'


def link_host(url: str) -> str:
    host = urlsplit(url).netloc.lower().split('@')[-1].split(':')[0]
    return host[4:] if host.startswith('www.') else host


def is_skipped_link(url: str) -> bool:
    host = link_host(url)
    return not host or any(host == h or host.endswith('.' + h) for h in SKIP_LINK_HOSTS)


def split_list(value: str) -> list[str]:
    return value.split(';') if value else []


def rows_for_tweet(t: dict) -> list[dict]:
    base = {c: t.get(c, '') for c in MEDIA_COLUMNS if c in t}
    base['scraped_account'] = t['scraped_account']
    types, urls = split_list(t['media_types']), split_list(t['media_urls'])
    native = []
    for i, media_type in enumerate(types):
        url = urls[i] if i < len(urls) else ''
        if not url:
            continue
        kind = 'photo' if media_type == 'photo' else f'{media_type}_thumb'
        native.append({**base, 'media_index': i + 1, 'media_kind': kind, 'source': 'native',
                       'source_url': url, 'page_url': ''})
    if native:
        return native
    links = [u for u in split_list(t['expanded_urls']) if u.startswith('http') and not is_skipped_link(u)]
    card = t['card_image_url']
    if links:
        return [{**base, 'media_index': 1, 'media_kind': 'link_image', 'source': 'link',
                 'source_url': card, 'page_url': links[0]}]
    if card:
        return [{**base, 'media_index': 1, 'media_kind': 'card_image', 'source': 'card',
                 'source_url': card, 'page_url': ''}]
    return []


def write_csv_atomic(frame: pd.DataFrame, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    frame.to_csv(tmp, index=False, encoding='utf-8-sig')
    try:
        os.replace(tmp, path)
    except PermissionError:
        tmp.unlink(missing_ok=True)
        raise SystemExit(f'Cannot write {path.name}: close it in Excel and rerun.')


def build(brand: str, seasons=DEFAULT_SEASONS, include_replies: bool = False) -> Path:
    brand = resolve_brand(brand)
    tweets = pd.read_csv(compiled_files()[brand], dtype=str, keep_default_na=False, encoding='utf-8-sig')
    tweets = tweets[tweets['season_window'].isin(seasons)]
    if not include_replies:
        to_other = (tweets['is_reply'] == 'true') & (
            tweets['in_reply_to_username'].str.lower() != tweets['author_username'].str.lower())
        tweets = tweets[~to_other]
    rows = [r for t in tweets.to_dict('records') for r in rows_for_tweet(t)]
    media = pd.DataFrame(rows, columns=MEDIA_COLUMNS)
    out = media_csv_path(brand, seasons)
    write_csv_atomic(media, out)
    by_source = media.drop_duplicates('tweet_id')['source'].value_counts().to_dict()
    print(f'{brand:20s} tweets={len(tweets):6d} with_image_candidate={media["tweet_id"].nunique():6d} '
          f'rows={len(media):6d} by_source={by_source}')
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--brand', action='append', help='Brand as in the compiled file prefix (repeatable)')
    group.add_argument('--all', action='store_true', help='Every brand in X_Compiled_Data')
    ap.add_argument('--seasons', nargs='+', default=list(DEFAULT_SEASONS))
    ap.add_argument('--include-replies', action='store_true', help='Keep replies to other accounts')
    args = ap.parse_args()
    for brand in (compiled_files() if args.all else args.brand):
        build(brand, tuple(args.seasons), args.include_replies)
    print(f'Output: {IMAGE_DATA_DIR}')


if __name__ == '__main__':
    main()
