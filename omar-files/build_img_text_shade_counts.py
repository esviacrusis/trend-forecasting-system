import csv
from collections import defaultdict, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / 'Img_Text_Shade_Counts'
OUT_DIR.mkdir(parents=True, exist_ok=True)
MAPPING = ROOT / 'ISCC-NBS_All_Levels_PDF_Centroid_Mapping.csv'

MIN_UNIQUE_MEDIA_FOR_L3 = 30

def clean(value):
    return (value or '').strip()

def na(value):
    value = clean(value)
    return value if value else 'N/A'

def load_csv(path):
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

mapping_rows = load_csv(MAPPING)
mapping_by_name_hex = {
    (clean(r['level_3_name']).casefold(), clean(r['level_3_hex']).upper()): r
    for r in mapping_rows
}
mapping_by_name = defaultdict(list)
for r in mapping_rows:
    mapping_by_name[clean(r['level_3_name']).casefold()].append(r)

SOURCES = [
    ('Image', 'Instagram', ROOT / 'Social_Color_Extractions' / 'Color_Ext_Pipeline' / 'Instagram_Images_Color_Ext.csv'),
    ('Image', 'X', ROOT / 'Social_Color_Extractions' / 'Color_Ext_Pipeline' / 'X_Images_Color_Ext.csv'),
    ('Text', 'Instagram', ROOT / 'Social_Color_Extractions' / 'Caption_Text_To_Color' / 'Instagram - Caption_Text_To_Color - media_level_iscc_nbs.csv'),
    ('Text', 'X', ROOT / 'Social_Color_Extractions' / 'Caption_Text_To_Color' / 'X - Caption_Text_To_Color - media_level_iscc_nbs.csv'),
]

groups = defaultdict(lambda: {'rows': 0, 'media': set()})
for source_type, platform, path in SOURCES:
    rows = load_csv(path)
    for row in rows:
        l3_name = clean(row.get('iscc_nbs_std_name'))
        l3_hex = clean(row.get('iscc_nbs_std_hex')).upper()
        mapping = mapping_by_name_hex.get((l3_name.casefold(), l3_hex))
        if mapping is None and l3_name:
            candidates = mapping_by_name.get(l3_name.casefold(), [])
            if len(candidates) == 1:
                mapping = candidates[0]
        if mapping is None:
            continue
        brand = clean(row.get('account_name'))
        season = na(row.get('season_window'))
        if platform == 'Instagram':
            record_id = clean(row.get('post_id'))
            media_index = clean(row.get('media_index'))
            media_url = clean(row.get('image_url' if source_type == 'Image' else 'media_url'))
        else:
            record_id = clean(row.get('tweet_id' if source_type == 'Image' else 'post_id'))
            media_index = clean(row.get('media_index'))
            media_url = clean(row.get('image_url' if source_type == 'Image' else 'media_url'))
        media_key = (record_id, media_index, media_url)
        key = (source_type, platform, brand, season, mapping['level_3_id'])
        groups[key]['rows'] += 1
        groups[key]['media'].add(media_key)

# Parent totals are calculated on unique media records, preventing multiple color ranks
# from making an L2/L1 family appear more supported than it is.
parent_totals = defaultdict(set)
for (source_type, platform, brand, season, l3_id), value in groups.items():
    mapping = next(r for r in mapping_rows if r['level_3_id'] == l3_id)
    base = (source_type, platform, brand, season)
    parent_totals[base + ('L2', mapping['level_2_id'])].update(value['media'])
    parent_totals[base + ('L1', mapping['level_1_id'])].update(value['media'])

output_rows = []
for (source_type, platform, brand, season, l3_id), value in sorted(groups.items()):
    mapping = next(r for r in mapping_rows if r['level_3_id'] == l3_id)
    base = (source_type, platform, brand, season)
    l3_media_count = len(value['media'])
    l2_media_count = len(parent_totals[base + ('L2', mapping['level_2_id'])])
    l1_media_count = len(parent_totals[base + ('L1', mapping['level_1_id'])])
    if l3_media_count >= MIN_UNIQUE_MEDIA_FOR_L3:
        decision = 'Direct L3 forecast'
        forecast_level = 'L3'
        fallback = ''
    elif l2_media_count >= MIN_UNIQUE_MEDIA_FOR_L3:
        decision = 'Group to L2'
        forecast_level = 'L2'
        fallback = mapping['level_2_name']
    else:
        decision = 'Group to L1'
        forecast_level = 'L1'
        fallback = mapping['level_1_name']
    output_rows.append({
        'source_type': source_type,
        'platform': platform,
        'brand_or_account': brand,
        'season_window': season,
        'level_3_id': mapping['level_3_id'],
        'level_3_name': mapping['level_3_name'],
        'level_3_hex': mapping['level_3_hex'],
        'level_2_id': mapping['level_2_id'],
        'level_2_name': mapping['level_2_name'],
        'level_2_hex': mapping['level_2_hex'],
        'level_1_id': mapping['level_1_id'],
        'level_1_name': mapping['level_1_name'],
        'level_1_hex': mapping['level_1_hex'],
        'observation_count': value['rows'],
        'unique_media_count': l3_media_count,
        'l2_unique_media_count': l2_media_count,
        'l1_unique_media_count': l1_media_count,
        'share_basis': 'unique media records for support decision; observation_count retained for audit',
        'l3_forecast_decision': decision,
        'recommended_forecast_level': forecast_level,
        'fallback_parent_name': fallback,
        'minimum_unique_media_for_direct_l3': MIN_UNIQUE_MEDIA_FOR_L3,
    })

fields = list(output_rows[0].keys()) if output_rows else []
output = OUT_DIR / 'Img_Text_Shade_Counts.csv'
with output.open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output_rows)

summary = defaultdict(lambda: {'rows': 0, 'direct_l3': 0, 'l2': 0, 'l1': 0})
for row in output_rows:
    key = (row['source_type'], row['platform'])
    summary[key]['rows'] += 1
    summary[key][{'Direct L3 forecast': 'direct_l3', 'Group to L2': 'l2', 'Group to L1': 'l1'}[row['l3_forecast_decision']]] += 1

print({'output': str(output), 'rows': len(output_rows), 'summary': dict(summary)})
