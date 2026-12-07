import argparse
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
ORIGINAL_DIR = ROOT / 'Instagram_original_Data'
FILTERED_DIR = ORIGINAL_DIR / 'Instagram_Filtered_Data'
CLEANED_DIR = ORIGINAL_DIR / 'Instagram_Cleaned_Data'

SEASON_BY_YEAR = {2023: 'SS2024', 2024: 'SS2025', 2025: 'SS2026'}
URL_PATTERN = re.compile(r'https?://\S+|www\.\S+')
HASHTAG_PATTERN = re.compile(r'#(\w+)', re.UNICODE)
MENTION_PATTERN = re.compile(r'@([A-Za-z0-9._]+)')
SCRAPE_DATE_PATTERN = re.compile(r'dataset_instagram-scraper_(\d{4}-\d{2}-\d{2})')
SLIDE_KIND = {'1': 'carousel_image', '2': 'carousel_video_cover'}

POST_COLUMNS = [
    'post_id', 'post_url', 'created_at', 'season_window',
    'scraped_account', 'source_accounts', 'account_handle', 'is_own_post',
    'follower_count', 'follower_count_snapshot_date',
    'post_type', 'media_count',
    'caption_text', 'caption_clean', 'hashtags', 'mentions', 'coowners', 'tagged_accounts',
    'like_count', 'likes_hidden', 'comment_count', 'video_play_count',
    'is_paid_partnership', 'is_pinned', 'location_name',
    'source_file', 'original_source_file', 'ordered_flag', 'run_id', 'cleaned_at_utc',
]
MEDIA_COLUMNS = [
    'post_id', 'scraped_account', 'post_type', 'media_index', 'media_kind',
    'media_url', 'slide_view_url', 'width', 'height', 'link_expires_at', 'run_id',
]
LOG_COLUMNS = ['post_id', 'source_file', 'action', 'detail']


def is_true(value) -> bool:
    return str(value).strip().lower() == 'true'


def blank_to_none(value):
    text = '' if value is None else str(value).strip()
    return text or None


def unique_join(items) -> str | None:
    seen = []
    for item in items:
        if item and item not in seen:
            seen.append(item)
    return ';'.join(seen) or None


def link_expiry(url: str | None) -> str | None:
    match = re.search(r'[?&]oe=([0-9A-Fa-f]+)', url or '')
    if not match:
        return None
    return datetime.fromtimestamp(int(match.group(1), 16), timezone.utc).isoformat()


def find_original_file(brand: str) -> Path | None:
    matches = sorted(ORIGINAL_DIR.glob(f'{brand} - *.csv'))
    return matches[0] if matches else None


def numbered_columns(columns, prefix: str, suffix: str) -> list[str]:
    pattern = re.compile(rf'^{re.escape(prefix)}/(\d+)/{re.escape(suffix)}$')
    found = [(int(m.group(1)), c) for c in columns if (m := pattern.match(c))]
    return [c for _, c in sorted(found)]


def derive_post_type(row) -> str:
    if is_true(row['isCarousel']):
        return 'carousel'
    if is_true(row['isVideo']):
        return 'reel'
    return 'feed'


def clean_caption(caption: str) -> str | None:
    text = URL_PATTERN.sub(' ', caption.lower())
    text = text.replace('#', ' ')
    text = re.sub(r'\s+', ' ', text).strip()
    return text or None


def load_filtered_file(path: Path):
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    brand, ordered_flag = [part.strip() for part in path.name.split(' - ')[:2]]
    original = find_original_file(brand)
    scrape_date = None
    if original is not None and (match := SCRAPE_DATE_PATTERN.search(original.name)):
        scrape_date = match.group(1)
    frame['_source_file'] = path.name
    frame['_original_source_file'] = original.name if original is not None else None
    frame['_ordered_flag'] = ordered_flag
    frame['_scrape_date'] = scrape_date
    frame['_scraped_account'] = (
        frame['inputSource'].str.extract(r'instagram\.com/([^/?#]+)', expand=False).str.lower()
    )
    return frame


def drop_within_file_duplicates(frame: pd.DataFrame, log: list) -> pd.DataFrame:
    dup_mask = frame.duplicated('id', keep='first')
    for _, row in frame[dup_mask].iterrows():
        log.append({
            'post_id': row['id'], 'source_file': row['_source_file'],
            'action': 'duplicate_removed',
            'detail': 'same post_id repeated within file; kept first occurrence',
        })
    return frame[~dup_mask]


def drop_cross_file_duplicates(frame: pd.DataFrame, log: list) -> pd.DataFrame:
    frame = frame.copy()
    frame['_is_own'] = frame['owner/username'].str.lower() == frame['_scraped_account']
    frame['_source_accounts'] = frame.groupby('id')['_scraped_account'].transform(
        lambda s: ';'.join(sorted(set(s)))
    )
    frame = frame.sort_values(['id', '_is_own'], ascending=[True, False], kind='stable')
    dup_mask = frame.duplicated('id', keep='first')
    for _, row in frame[dup_mask].iterrows():
        log.append({
            'post_id': row['id'], 'source_file': row['_source_file'],
            'action': 'duplicate_removed',
            'detail': f"same post_id in multiple account files ({row['_source_accounts']}); kept one row",
        })
    return frame[~dup_mask]


def build_post_row(row, columns, coowner_cols, run_id: str, cleaned_at: str, log: list) -> dict:
    caption = row['caption'] or ''
    scraped = row['_scraped_account']
    owner = (row['owner/username'] or '').lower()
    is_own = owner == scraped
    post_type = derive_post_type(row)
    created = pd.Timestamp(row['createdAt']).tz_convert('UTC')

    hashtags = unique_join(tag.lower() for tag in HASHTAG_PATTERN.findall(caption))
    mentions = unique_join(m.lower().rstrip('.') for m in MENTION_PATTERN.findall(caption))
    coowners = unique_join((row[c] or '').lower() for c in coowner_cols)
    tagged = unique_join(
        [*(mentions.split(';') if mentions else []), *(coowners.split(';') if coowners else [])]
    )

    likes_hidden = is_true(row['isLikeAndViewCountsDisabled'])
    like_count = blank_to_none(row['likeCount'])
    if likes_hidden:
        log.append({
            'post_id': row['id'], 'source_file': row['_source_file'],
            'action': 'like_count_set_missing',
            'detail': f'likes hidden by account; scraped value {like_count!r} replaced with blank',
        })
        like_count = None

    follower_count = blank_to_none(row['owner/followerCount'])
    if not is_own and follower_count is not None:
        log.append({
            'post_id': row['id'], 'source_file': row['_source_file'],
            'action': 'follower_count_blanked',
            'detail': f'post owned by @{owner}, not @{scraped}; follower count belonged to scraped account',
        })
        follower_count = None

    if post_type == 'carousel':
        media_count = sum(1 for c in columns['slide_urls'] if row[c])
    else:
        media_count = 1

    return {
        'post_id': row['id'],
        'post_url': blank_to_none(row['url']),
        'created_at': created.isoformat(),
        'season_window': SEASON_BY_YEAR.get(created.year),
        'scraped_account': scraped,
        'source_accounts': row.get('_source_accounts') or scraped,
        'account_handle': owner or None,
        'is_own_post': is_own,
        'follower_count': follower_count,
        'follower_count_snapshot_date': row['_scrape_date'],
        'post_type': post_type,
        'media_count': media_count,
        'caption_text': caption or None,
        'caption_clean': clean_caption(caption),
        'hashtags': hashtags,
        'mentions': mentions,
        'coowners': coowners,
        'tagged_accounts': tagged,
        'like_count': like_count,
        'likes_hidden': likes_hidden,
        'comment_count': blank_to_none(row['commentCount']),
        'video_play_count': blank_to_none(row['video/playCount']) if post_type == 'reel' else None,
        'is_paid_partnership': is_true(row['isPaidPartnership']),
        'is_pinned': is_true(row['isPinned']),
        'location_name': blank_to_none(row['location/name']),
        'source_file': row['_source_file'],
        'original_source_file': row['_original_source_file'],
        'ordered_flag': row['_ordered_flag'],
        'run_id': run_id,
        'cleaned_at_utc': cleaned_at,
    }


def build_media_rows(row, columns, post_type: str, run_id: str) -> list[dict]:
    base = {'post_id': row['id'], 'scraped_account': row['_scraped_account'],
            'post_type': post_type, 'run_id': run_id}
    post_url = blank_to_none(row['url'])
    rows = []

    def add(index, kind, url, width=None, height=None):
        if not url:
            return
        view_url = post_url
        if post_url and post_type == 'carousel':
            view_url = f"{post_url.rstrip('/')}/?img_index={index + 1}"
        rows.append({**base, 'media_index': index, 'media_kind': kind, 'media_url': url,
                     'slide_view_url': view_url,
                     'width': blank_to_none(width), 'height': blank_to_none(height),
                     'link_expires_at': link_expiry(url)})

    if post_type == 'carousel':
        for index, url_col in enumerate(columns['slide_urls']):
            slide_type = row.get(url_col.replace('/url', '/type'), '')
            add(index, SLIDE_KIND.get(slide_type, 'carousel_unknown'), row[url_col],
                row.get(url_col.replace('/url', '/width')), row.get(url_col.replace('/url', '/height')))
    elif post_type == 'reel':
        add(0, 'reel_cover', row['image/url'], row['image/width'], row['image/height'])
        add(0, 'reel_video', row['video/url'], row['video/width'], row['video/height'])
    else:
        add(0, 'image', row['image/url'], row['image/width'], row['image/height'])
    return rows


def write_summary(path: Path, posts: pd.DataFrame, media: pd.DataFrame, log: pd.DataFrame,
                  rows_read: int, run_id: str, files: list[Path]):
    lines = [
        f'run_id: {run_id}',
        f'generated_at_utc: {datetime.now(timezone.utc).isoformat()}',
        f'input files ({len(files)}):',
        *[f'  - {f.name}' for f in files],
        '',
        f'rows read:                 {rows_read}',
        f'duplicates removed:        {int((log["action"] == "duplicate_removed").sum()) if len(log) else 0}',
        f'unique posts written:      {len(posts)}',
        f'media rows written:        {len(media)}',
        f'like counts set missing:   {int((log["action"] == "like_count_set_missing").sum()) if len(log) else 0}',
        f'follower counts blanked:   {int((log["action"] == "follower_count_blanked").sum()) if len(log) else 0}',
        '',
        'posts by scraped account and season:',
        posts.groupby(['scraped_account', 'season_window']).size().unstack(fill_value=0).to_string(),
        '',
        'post_type:', posts['post_type'].value_counts().to_string(),
        '',
        'is_own_post:', posts['is_own_post'].value_counts().to_string(),
        '',
        'media_kind:', media['media_kind'].value_counts().to_string() if len(media) else '(none)',
        '',
        f'posts with >=1 hashtag:    {posts["hashtags"].notna().sum()}',
        f'posts with >=1 mention:    {posts["mentions"].notna().sum()}',
        f'posts with coowners:       {posts["coowners"].notna().sum()}',
        f'paid partnerships:         {int(posts["is_paid_partnership"].sum())}',
    ]
    if len(media) and media['link_expires_at'].notna().any():
        lines += ['', f'media links expire between {media["link_expires_at"].min()} and '
                      f'{media["link_expires_at"].max()} (signed CDN links)']
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def run(brand: str | None, filtered_dir: Path | None = None,
        cleaned_dir: Path | None = None, tag: str = 'SS2025_SS2026'):
    input_dir = filtered_dir or FILTERED_DIR
    output_dir = cleaned_dir or CLEANED_DIR
    files = sorted(input_dir.glob('*.csv'))
    if brand:
        files = [f for f in files if f.name.split(' - ')[0].casefold() == brand.casefold()]
        if not files:
            raise SystemExit(f'No filtered file found for brand {brand!r} in {FILTERED_DIR}')

    run_id = str(uuid.uuid4())
    cleaned_at = datetime.now(timezone.utc).isoformat()
    log: list[dict] = []

    frames = [load_filtered_file(f) for f in files]
    rows_read = sum(len(f) for f in frames)
    frames = [drop_within_file_duplicates(f, log) for f in frames]
    combined = pd.concat(frames, ignore_index=True)
    combined = drop_cross_file_duplicates(combined, log)

    columns = {'slide_urls': numbered_columns(combined.columns, 'carouselMedia', 'url')}
    coowner_cols = numbered_columns(combined.columns, 'coowners', 'username')
    for col in ('location/name', 'video/playCount', 'video/url', 'video/width', 'video/height'):
        if col not in combined.columns:
            combined[col] = ''

    post_rows, media_rows = [], []
    for _, row in combined.iterrows():
        post = build_post_row(row, columns, coowner_cols, run_id, cleaned_at, log)
        post_rows.append(post)
        media_rows.extend(build_media_rows(row, columns, post['post_type'], run_id))

    posts = pd.DataFrame(post_rows, columns=POST_COLUMNS).sort_values(['scraped_account', 'created_at'])
    media = pd.DataFrame(media_rows, columns=MEDIA_COLUMNS)
    media = media.set_index('post_id').loc[posts['post_id'].unique()].reset_index()[MEDIA_COLUMNS]
    log_df = pd.DataFrame(log, columns=LOG_COLUMNS)

    brand_name = files[0].name.split(' - ')[0] if brand else ''
    out_dir = output_dir / f'{brand_name}_cleaned' if brand else output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = f'{brand_name} - ' if brand else ''
    posts_path = out_dir / f'{prefix}instagram_posts_cleaned_{tag}.csv'
    media_path = out_dir / f'{prefix}instagram_media_{tag}.csv'
    log_path = out_dir / f'{prefix}cleaning_log_{tag}.csv'
    summary_path = out_dir / f'{prefix}cleaning_summary_{tag}.txt'

    posts.to_csv(posts_path, index=False, encoding='utf-8-sig')
    media.to_csv(media_path, index=False, encoding='utf-8-sig')
    log_df.to_csv(log_path, index=False, encoding='utf-8-sig')
    write_summary(summary_path, posts, media, log_df, rows_read, run_id, files)

    print(summary_path.read_text(encoding='utf-8'))
    for path in (posts_path, media_path, log_path, summary_path):
        print(f'Saved: {path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Clean filtered Instagram scraper exports.')
    parser.add_argument('--brand', default=None, help='Only clean this brand file, e.g. Dior')
    parser.add_argument('--filtered-dir', default=None, help='Alternate directory containing filtered input CSVs')
    parser.add_argument('--cleaned-dir', default=None, help='Alternate output directory')
    parser.add_argument('--tag', default='SS2025_SS2026', help='Output season tag, e.g. SS2024')
    args = parser.parse_args()
    run(args.brand,
        Path(args.filtered_dir) if args.filtered_dir else None,
        Path(args.cleaned_dir) if args.cleaned_dir else None,
        args.tag)
