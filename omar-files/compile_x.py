"""Compile the original X/Twitter Apify exports into one CSV per brand with a fixed set of columns.

For each export the JSON is used when present (complete record), otherwise the CSV.
Tweets appearing in more than one export of the same brand are kept once (first file in
date order) and listed in the log.

Usage:
    python compile_x.py              # all brands
    python compile_x.py --brand Dior
"""
import argparse
import csv
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'X_Original_Data'
OUT = SRC / 'X_Compiled_Data'

SEASON_BY_YEAR = {2023: 'SS2024', 2024: 'SS2025', 2025: 'SS2026'}
STAMP = re.compile(r'dataset_x-tweet-scraper_(\d{4}-\d{2}-\d{2})_(\d{2})-(\d{2})-(\d{2})-\d+$')
STATUS_ID = re.compile(r'/status/(\d+)')
HASHTAG = re.compile(r'(?<![\w&])#(\w+)')
MENTION = re.compile(r'(?<![\w@])@(\w{1,15})\b')

COLUMNS = [
    'scraped_account', 'source_file', 'ordered_flag', 'scrape_date', 'season_window', 'run_id',
    'tweet_id', 'tweet_url', 'conversation_id', 'created_at', 'lang', 'text', 'text_full',
    'is_reply', 'is_quote', 'is_note_tweet', 'possibly_sensitive',
    'in_reply_to_id', 'in_reply_to_username', 'quoted_tweet_id',
    'like_count', 'retweet_count', 'reply_count', 'quote_count', 'view_count', 'bookmark_count',
    'hashtags', 'mentions', 'expanded_urls',
    'media_count', 'media_types', 'media_urls', 'media_dimensions', 'video_urls', 'video_duration_ms',
    'card_title', 'card_description', 'card_domain', 'card_image_url',
    'author_id', 'author_username', 'author_name', 'author_followers', 'author_following',
    'author_statuses_count', 'author_verified', 'author_is_blue_verified', 'author_verified_type',
    'author_description', 'author_location', 'author_created_at',
]


def long_path(p: Path) -> str:
    return '\\\\?\\' + str(p.resolve())


def unflatten(flat: dict) -> dict:
    """Turn Apify CSV keys like 'media/0/type' back into nested dicts/lists."""
    root = {}
    for key, value in flat.items():
        if value == '':
            continue
        parts = key.split('/')
        node = root
        for i, part in enumerate(parts):
            last = i == len(parts) - 1
            if isinstance(node, list):
                idx = int(part)
                while len(node) <= idx:
                    node.append(None)
                if last:
                    node[idx] = value
                else:
                    if node[idx] is None:
                        node[idx] = [] if parts[i + 1].isdigit() else {}
                    node = node[idx]
            else:
                if last:
                    node[part] = value
                else:
                    if part not in node or not isinstance(node[part], (dict, list)):
                        node[part] = [] if parts[i + 1].isdigit() else {}
                    node = node[part]
    return root


def load_records(csv_path: Path):
    stamp = csv_path.stem.split(' - ')[-1]
    stamp = 'dataset_' + stamp.split('dataset_')[-1]
    for j in SRC.glob('*.json'):
        if j.stem.endswith(stamp):
            with open(long_path(j), encoding='utf-8') as fh:
                return json.load(fh), 'json', j.name
    text = open(long_path(csv_path), 'rb').read().decode('utf-8-sig')
    reader = csv.DictReader(io.StringIO(text, newline=''))
    return [unflatten(r) for r in reader], 'csv', csv_path.name


def get(d, *path):
    for p in path:
        if isinstance(d, dict):
            d = d.get(p)
        elif isinstance(d, list) and isinstance(p, int) and p < len(d):
            d = d[p]
        else:
            return None
    return d


def s(value) -> str:
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def boolean(value) -> str:
    v = s(value).lower()
    return v if v in ('true', 'false') else ''


def iso(created: str) -> str:
    try:
        return datetime.strptime(created, '%a %b %d %H:%M:%S %z %Y').astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    except (TypeError, ValueError):
        return ''


def as_list(value):
    if isinstance(value, list):
        return [v for v in value if v is not None]
    return []


def unique(items):
    seen, out = set(), []
    for item in items:
        key = item.lower()
        if item and key not in seen:
            seen.add(key)
            out.append(item)
    return out


def author_field(rec, name, nested=None):
    value = rec.get(f'author_{name}')
    if value in (None, ''):
        value = get(rec, 'author', nested or name)
    return value


def best_video(media: dict) -> str:
    variants = [v for v in as_list(media.get('video_variants')) if isinstance(v, dict)]
    mp4 = [v for v in variants if 'mp4' in s(v.get('content_type'))]
    if not mp4:
        return ''
    return s(max(mp4, key=lambda v: int(s(v.get('bitrate')) or 0)).get('url'))


def parse_file_name(path: Path):
    parts = [p.strip() for p in path.stem.split(' - ')]
    brand, flag = parts[0], parts[1]
    m = STAMP.search(path.stem)
    scrape_date = m.group(1) if m else ''
    return brand, flag, scrape_date


def build_row(rec, brand, flag, scrape_date, source_name, run_id):
    url = s(rec.get('url') or rec.get('tweet_url') or rec.get('twitterUrl'))
    hit = STATUS_ID.search(url)
    tweet_id = s(rec.get('id'))
    if hit and (not tweet_id.isdigit()):
        tweet_id = hit.group(1)
    created = iso(s(rec.get('created_at') or rec.get('createdAt')))
    year = int(created[:4]) if created else None

    text = s(rec.get('text'))
    note_text = s(get(rec, 'note_tweet', 'text'))
    text_full = note_text or text

    entities = rec.get('entities') or {}
    note_entities = get(rec, 'note_tweet', 'entities') or {}
    tags = [s(h.get('text')) for src in (entities, note_entities)
            for h in as_list(src.get('hashtags')) if isinstance(h, dict)]
    tags += HASHTAG.findall(text_full)
    mentions = [s(m.get('screen_name')) for src in (entities, note_entities)
                for m in as_list(src.get('user_mentions')) if isinstance(m, dict)]
    mentions += MENTION.findall(text_full)
    urls = [s(u.get('expanded_url')) for src in (entities, note_entities)
            for u in as_list(src.get('urls')) if isinstance(u, dict)]

    media = [m for m in as_list(rec.get('media')) if isinstance(m, dict)]
    card = rec.get('card') if isinstance(rec.get('card'), dict) else {}
    bv = card.get('binding_values') if isinstance(card.get('binding_values'), dict) else {}

    def card_val(name):
        v = bv.get(name)
        return s(v.get('url') if isinstance(v, dict) else v)

    return {
        'scraped_account': brand,
        'source_file': source_name,
        'ordered_flag': flag,
        'scrape_date': scrape_date,
        'season_window': SEASON_BY_YEAR.get(year, ''),
        'run_id': run_id,
        'tweet_id': tweet_id,
        'tweet_url': url,
        'conversation_id': s(rec.get('conversation_id') or rec.get('conversationId')),
        'created_at': created,
        'lang': s(rec.get('lang')),
        'text': text,
        'text_full': text_full,
        'is_reply': boolean(rec.get('is_reply')),
        'is_quote': boolean(rec.get('is_quote_status')),
        'is_note_tweet': boolean(rec.get('is_note_tweet')),
        'possibly_sensitive': boolean(rec.get('possibly_sensitive')),
        'in_reply_to_id': s(rec.get('in_reply_to_id')),
        'in_reply_to_username': s(rec.get('in_reply_to_username')),
        'quoted_tweet_id': s(rec.get('quoted_tweet_id')),
        'like_count': s(rec.get('like_count')),
        'retweet_count': s(rec.get('retweet_count')),
        'reply_count': s(rec.get('reply_count')),
        'quote_count': s(rec.get('quote_count')),
        'view_count': s(rec.get('view_count')),
        'bookmark_count': s(rec.get('bookmark_count')),
        'hashtags': ';'.join(unique(tags)),
        'mentions': ';'.join(unique(mentions)),
        'expanded_urls': ';'.join(unique(urls)),
        'media_count': str(len(media)),
        'media_types': ';'.join(s(m.get('type')) for m in media),
        'media_urls': ';'.join(s(m.get('media_url')) for m in media),
        'media_dimensions': ';'.join(f"{s(m.get('width'))}x{s(m.get('height'))}" if m.get('width') else '' for m in media),
        'video_urls': ';'.join(best_video(m) for m in media) if any(m.get('video_variants') for m in media) else '',
        'video_duration_ms': ';'.join(s(m.get('duration_millis')) for m in media) if any(m.get('duration_millis') for m in media) else '',
        'card_title': card_val('title'),
        'card_description': card_val('description'),
        'card_domain': card_val('domain') or card_val('vanity_url'),
        'card_image_url': card_val('photo_image_full_size') or card_val('summary_photo_image'),
        'author_id': s(author_field(rec, 'id')),
        'author_username': s(author_field(rec, 'username')),
        'author_name': s(author_field(rec, 'name')),
        'author_followers': s(author_field(rec, 'followers')),
        'author_following': s(author_field(rec, 'following')),
        'author_statuses_count': s(author_field(rec, 'statuses_count')),
        'author_verified': boolean(author_field(rec, 'verified')),
        'author_is_blue_verified': boolean(author_field(rec, 'is_blue_verified')),
        'author_verified_type': s(author_field(rec, 'verified_type')),
        'author_description': s(author_field(rec, 'description')),
        'author_location': s(author_field(rec, 'location')),
        'author_created_at': iso(s(author_field(rec, 'created_at'))),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--brand', help='Compile only this brand (name as in the file prefix)')
    args = ap.parse_args()

    run_id = datetime.now(timezone.utc).strftime('x_compile_%Y%m%dT%H%M%SZ')
    files = sorted(p for p in SRC.glob('*.csv') if 'dataset_x-tweet-scraper' in p.name)
    by_brand = {}
    for f in files:
        brand, _, _ = parse_file_name(f)
        if args.brand and brand.lower() != args.brand.lower():
            continue
        by_brand.setdefault(brand, []).append(f)
    if not by_brand:
        raise SystemExit('No matching files.')

    OUT.mkdir(exist_ok=True)
    log = []
    summary = []
    for brand, brand_files in sorted(by_brand.items()):
        rows, seen = [], {}
        for f in brand_files:
            _, flag, scrape_date = parse_file_name(f)
            records, kind, source_name = load_records(f)
            kept = dupes = 0
            for rec in records:
                row = build_row(rec, brand, flag, scrape_date, f.name, run_id)
                key = row['tweet_id'] or row['tweet_url']
                if key in seen:
                    dupes += 1
                    log.append([brand, f.name, row['tweet_id'], 'duplicate_dropped', f'kept from {seen[key]}'])
                    continue
                seen[key] = f.name
                rows.append(row)
                kept += 1
            log.append([brand, f.name, '', f'read_{kind}', f'{len(records)} records, {kept} kept, {dupes} duplicates; source={source_name}'])
        rows.sort(key=lambda r: (r['created_at'], r['tweet_id']))
        years = sorted({r['created_at'][:4] for r in rows if r['created_at']})
        out_path = OUT / f"{brand} - X - compiled - 01 AUG-30 NOV {'_'.join(years)}.csv"
        with open(long_path(out_path), 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.DictWriter(fh, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
        per_year = {y: sum(r['created_at'].startswith(y) for r in rows) for y in years}
        dup_total = sum(1 for e in log if e[0] == brand and e[3] == 'duplicate_dropped')
        summary.append([brand, len(brand_files), len(rows), dup_total, per_year,
                        rows[0]['created_at'] if rows else '', rows[-1]['created_at'] if rows else '', out_path.name])
        print(f'{brand:20s} files={len(brand_files)} tweets={len(rows):6d} duplicates_dropped={dup_total:4d} by_year={per_year}')

    suffix = f'_{args.brand}' if args.brand else ''
    with open(OUT / f'compile_log{suffix}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(['brand', 'source_file', 'tweet_id', 'event', 'detail'])
        w.writerows(log)
    with open(OUT / f'compile_summary{suffix}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(['brand', 'source_files', 'tweets', 'duplicates_dropped', 'tweets_by_year', 'first_created_at', 'last_created_at', 'output_file'])
        w.writerows(summary)
    print(f'Output: {OUT}')


if __name__ == '__main__':
    main()
