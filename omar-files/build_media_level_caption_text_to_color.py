import csv
import re
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / 'Social_Color_Extractions' / 'Caption_Text_To_Color'

def split_indices(value):
    if not value or not value.strip():
        return []
    return [x.strip() for x in re.split(r'\s*;\s*|\s*\|\s*', value) if x.strip()]

def split_urls(value):
    if not value or not value.strip():
        return []
    return [x.strip() for x in re.split(r'\s*\|\s*', value) if x.strip()]

def unique_join(values):
    seen = OrderedDict()
    for value in values:
        value = (value or '').strip()
        if value:
            seen[value] = None
    return ' | '.join(seen.keys())

def slide_url(post_url, index):
    if not post_url or index is None or str(index).strip() == '':
        return ''
    try:
        one_based = int(str(index).strip()) + 1
    except ValueError:
        return ''
    return f'{post_url}&img_index={one_based}' if '?' in post_url else f'{post_url}?img_index={one_based}'

def build(platform, source_name, output_name, include_slide):
    source = OUT_DIR / source_name
    output = OUT_DIR / output_name
    with source.open('r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f'No rows in {source}')

    base_fields = list(rows[0].keys())
    remove = {'media_indices', 'media_urls'}
    fields = [x for x in base_fields if x not in remove]
    insert_at = fields.index('media_count') + 1 if 'media_count' in fields else len(fields)
    fields[insert_at:insert_at] = ['media_index', 'media_url']
    if include_slide:
        fields.insert(fields.index('post_url') + 1, 'slide_view_url')

    grouped = OrderedDict()
    omitted_without_media = 0
    expanded_media = 0
    for row in rows:
        indices = split_indices(row.get('media_indices', ''))
        urls = split_urls(row.get('media_urls', ''))
        if not urls:
            omitted_without_media += 1
            continue
        if not indices:
            indices = [str(i) for i in range(len(urls))]
        if len(indices) < len(urls):
            indices += [str(i) for i in range(len(indices), len(urls))]
        if len(urls) < len(indices):
            indices = indices[:len(urls)]
        for index, url in zip(indices, urls):
            expanded_media += 1
            key = (row.get('post_id', ''), str(index), url)
            if key not in grouped:
                item = {field: '' for field in fields}
                for field in fields:
                    if field not in {'media_index', 'media_url', 'slide_view_url'}:
                        item[field] = row.get(field, '')
                item['media_index'] = str(index)
                item['media_url'] = url
                if include_slide:
                    item['slide_view_url'] = slide_url(row.get('post_url', ''), index)
                grouped[key] = {field: [item[field]] for field in fields}
            else:
                item = grouped[key]
                for field in fields:
                    if field not in {'media_index', 'media_url', 'slide_view_url'}:
                        item[field].append(row.get(field, ''))

    output_rows = []
    for values in grouped.values():
        output_rows.append({field: unique_join(values[field]) for field in fields})

    with output.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    print({
        'platform': platform,
        'source_rows': len(rows),
        'expanded_media_records': expanded_media,
        'output_media_rows': len(output_rows),
        'omitted_source_rows_without_media_url': omitted_without_media,
        'output': str(output),
    })

build('X', 'X - Caption_Text_To_Color.csv', 'X - Caption_Text_To_Color - media_level.csv', False)
build('Instagram', 'Instagram - Caption_Text_To_Color.csv', 'Instagram - Caption_Text_To_Color - media_level.csv', True)
