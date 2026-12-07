import csv
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / 'Social_Color_Extractions' / 'Combined_Caption_Img_Ext'
OUT_DIR.mkdir(parents=True, exist_ok=True)

def clean(value):
    return (value or '').strip()

def unique_join(values):
    seen = OrderedDict()
    for value in values:
        value = clean(value)
        if value:
            seen[value] = None
    return ' | '.join(seen.keys())

def color_key(name, hex_code):
    return clean(name), clean(hex_code)

def load_rows(path):
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def make_media_key(row, platform, image=False):
    if platform == 'Instagram':
        record_id = clean(row.get('post_id'))
        media_index = clean(row.get('media_index'))
        media_url = clean(row.get('image_url' if image else 'media_url'))
    else:
        record_id = clean(row.get('tweet_id' if image else 'post_id'))
        media_index = clean(row.get('media_index'))
        media_url = clean(row.get('image_url' if image else 'media_url'))
    return record_id, media_index, media_url

def aggregate(items, fields):
    result = {}
    for field in fields:
        result[field] = unique_join([item.get(field, '') for item in items])
    return result

def build_instagram():
    image_path = ROOT / 'Social_Color_Extractions' / 'Color_Ext_Pipeline' / 'Instagram_Images_Color_Ext.csv'
    text_path = ROOT / 'Social_Color_Extractions' / 'Caption_Text_To_Color' / 'Instagram - Caption_Text_To_Color - media_level_iscc_nbs.csv'
    images, texts = load_rows(image_path), load_rows(text_path)
    return build_platform('Instagram', images, texts, True, OUT_DIR / 'Instagram_Combined_Caption_Img_Ext.csv')

def build_x():
    image_path = ROOT / 'Social_Color_Extractions' / 'Color_Ext_Pipeline' / 'X_Images_Color_Ext.csv'
    text_path = ROOT / 'Social_Color_Extractions' / 'Caption_Text_To_Color' / 'X - Caption_Text_To_Color - media_level_iscc_nbs.csv'
    images, texts = load_rows(image_path), load_rows(text_path)
    return build_platform('X', images, texts, False, OUT_DIR / 'X_Combined_Caption_Img_Ext.csv')

def build_platform(platform, image_rows, text_rows, instagram, output_path):
    image_by_media = OrderedDict()
    text_by_media = OrderedDict()
    media_info = OrderedDict()

    image_fields = [
        'run_id', 'local_path', 'image_width', 'image_height', 'color_extraction_status',
        'garment_coverage', 'color_rank', 'garment_region_percentage',
        'measured_dominant_shade_hex', 'iscc_nbs_delta_e_2000',
        'hue_aware_correction_applied', 'hue_aware_correction_reason',
        'color_confidence', 'color_quality_flag', 'review_required', 'color_method', 'analysis_scope'
    ]
    text_fields = [
        'original_caption_or_text', 'clean_caption_or_text', 'hashtags', 'color_hashtags',
        'lexicon_term', 'lexicon_color_name', 'lexicon_color_id', 'lexicon_hex',
        'lexicon_color_family', 'lexicon_term_source', 'match_source', 'match_type',
        'match_weight', 'match_snippet', 'apparel_context_present', 'iscc_nbs_delta_e_2000',
        'iscc_mapping_status', 'color_match_status', 'unmatched_color_candidates',
        'review_reasons', 'confidence', 'review_required', 'matching_method'
    ]

    def add_media_info(row, is_image):
        key = make_media_key(row, platform, is_image)
        if key not in media_info:
            if platform == 'Instagram':
                info = {
                    'record_id': key[0], 'post_url': clean(row.get('post_url')),
                    'slide_view_url': clean(row.get('slide_view_url')),
                    'account_name': clean(row.get('account_name')),
                    'account_handle': clean(row.get('account_handle')),
                    'created_at': clean(row.get('created_at')),
                    'season_window': clean(row.get('season_window')),
                    'media_kind': clean(row.get('media_kind' if is_image else 'post_type')),
                    'media_count': clean(row.get('media_count')),
                    'media_index': key[1], 'media_url': key[2],
                }
            else:
                info = {
                    'record_id': key[0], 'post_url': clean(row.get('tweet_url' if is_image else 'post_url')),
                    'account_name': clean(row.get('account_name')),
                    'account_handle': clean(row.get('author_username' if is_image else 'account_handle')),
                    'created_at': clean(row.get('created_at')),
                    'season_window': clean(row.get('season_window')),
                    'media_kind': clean(row.get('media_kind' if is_image else 'post_type')),
                    'media_count': clean(row.get('media_count')),
                    'media_index': key[1], 'media_url': key[2],
                }
            media_info[key] = info

    for row in image_rows:
        key = make_media_key(row, platform, True)
        add_media_info(row, True)
        pair = color_key(row.get('iscc_nbs_std_name'), row.get('iscc_nbs_std_hex'))
        image_by_media.setdefault(key, OrderedDict()).setdefault(pair, []).append(row)
    for row in text_rows:
        key = make_media_key(row, platform, False)
        add_media_info(row, False)
        pair = color_key(row.get('iscc_nbs_std_name'), row.get('iscc_nbs_std_hex'))
        text_by_media.setdefault(key, OrderedDict()).setdefault(pair, []).append(row)

    output_fields = [
        'platform', 'record_id', 'account_name', 'account_handle', 'post_url',
        'created_at', 'season_window', 'media_index', 'media_kind', 'media_url', 'media_count'
    ]
    if instagram:
        output_fields.append('slide_view_url')
    output_fields += [
        'image_run_id', 'image_local_path', 'image_width', 'image_height',
        'image_color_rank', 'image_measured_dominant_shade_hex',
        'image_iscc_nbs_std_name', 'image_iscc_nbs_std_hex', 'image_iscc_nbs_delta_e_2000',
        'image_garment_coverage', 'image_garment_region_percentage',
        'image_hue_aware_correction_applied', 'image_color_confidence',
        'image_color_quality_flag', 'image_review_required', 'image_color_method', 'image_analysis_scope',
        'text_original_caption_or_text', 'text_clean_caption_or_text', 'text_hashtags',
        'text_color_hashtags', 'text_lexicon_term', 'text_lexicon_color_name',
        'text_lexicon_color_id', 'text_lexicon_hex', 'text_lexicon_color_family',
        'text_match_source', 'text_match_type', 'text_match_weight', 'text_match_snippet',
        'text_apparel_context_present', 'text_iscc_nbs_std_name', 'text_iscc_nbs_std_hex',
        'text_iscc_nbs_delta_e_2000', 'text_iscc_mapping_status', 'text_color_match_status',
        'text_unmatched_color_candidates', 'text_review_reasons', 'text_confidence',
        'text_review_required', 'text_matching_method',
        'combined_iscc_nbs_std_name', 'combined_iscc_nbs_std_hex', 'color_sources_present'
    ]

    output_rows = []
    all_keys = list(OrderedDict.fromkeys(list(media_info.keys()) + list(image_by_media.keys()) + list(text_by_media.keys())))
    for key in all_keys:
        image_colors = image_by_media.get(key, OrderedDict())
        text_colors = text_by_media.get(key, OrderedDict())
        pairs = list(OrderedDict.fromkeys(list(image_colors.keys()) + list(text_colors.keys())))
        if not pairs:
            pairs = [('', '')]
        for combined_name, combined_hex in pairs:
            info = media_info[key]
            ir = image_colors.get((combined_name, combined_hex), [])
            tr = text_colors.get((combined_name, combined_hex), [])
            # If a source has a different color, retain its fields on its own union row only.
            if not ir:
                ir = []
            if not tr:
                tr = []
            row = {
                'platform': platform, **info,
                'image_run_id': unique_join([x.get('run_id') for x in ir]),
                'image_local_path': unique_join([x.get('local_path') for x in ir]),
                'image_width': unique_join([x.get('image_width') for x in ir]),
                'image_height': unique_join([x.get('image_height') for x in ir]),
                'image_color_rank': unique_join([x.get('color_rank') for x in ir]),
                'image_measured_dominant_shade_hex': unique_join([x.get('measured_dominant_shade_hex') for x in ir]),
                'image_iscc_nbs_std_name': unique_join([x.get('iscc_nbs_std_name') for x in ir]),
                'image_iscc_nbs_std_hex': unique_join([x.get('iscc_nbs_std_hex') for x in ir]),
                'image_iscc_nbs_delta_e_2000': unique_join([x.get('iscc_nbs_delta_e_2000') for x in ir]),
                'image_garment_coverage': unique_join([x.get('garment_coverage') for x in ir]),
                'image_garment_region_percentage': unique_join([x.get('garment_region_percentage') for x in ir]),
                'image_hue_aware_correction_applied': unique_join([x.get('hue_aware_correction_applied') for x in ir]),
                'image_color_confidence': unique_join([x.get('color_confidence') for x in ir]),
                'image_color_quality_flag': unique_join([x.get('color_quality_flag') for x in ir]),
                'image_review_required': unique_join([x.get('review_required') for x in ir]),
                'image_color_method': unique_join([x.get('color_method') for x in ir]),
                'image_analysis_scope': unique_join([x.get('analysis_scope') for x in ir]),
                'text_original_caption_or_text': unique_join([x.get('original_caption_or_text') for x in tr]),
                'text_clean_caption_or_text': unique_join([x.get('clean_caption_or_text') for x in tr]),
                'text_hashtags': unique_join([x.get('hashtags') for x in tr]),
                'text_color_hashtags': unique_join([x.get('color_hashtags') for x in tr]),
                'text_lexicon_term': unique_join([x.get('lexicon_term') for x in tr]),
                'text_lexicon_color_name': unique_join([x.get('lexicon_color_name') for x in tr]),
                'text_lexicon_color_id': unique_join([x.get('lexicon_color_id') for x in tr]),
                'text_lexicon_hex': unique_join([x.get('lexicon_hex') for x in tr]),
                'text_lexicon_color_family': unique_join([x.get('lexicon_color_family') for x in tr]),
                'text_match_source': unique_join([x.get('match_source') for x in tr]),
                'text_match_type': unique_join([x.get('match_type') for x in tr]),
                'text_match_weight': unique_join([x.get('match_weight') for x in tr]),
                'text_match_snippet': unique_join([x.get('match_snippet') for x in tr]),
                'text_apparel_context_present': unique_join([x.get('apparel_context_present') for x in tr]),
                'text_iscc_nbs_std_name': unique_join([x.get('iscc_nbs_std_name') for x in tr]),
                'text_iscc_nbs_std_hex': unique_join([x.get('iscc_nbs_std_hex') for x in tr]),
                'text_iscc_nbs_delta_e_2000': unique_join([x.get('iscc_nbs_delta_e_2000') for x in tr]),
                'text_iscc_mapping_status': unique_join([x.get('iscc_mapping_status') for x in tr]),
                'text_color_match_status': unique_join([x.get('color_match_status') for x in tr]),
                'text_unmatched_color_candidates': unique_join([x.get('unmatched_color_candidates') for x in tr]),
                'text_review_reasons': unique_join([x.get('review_reasons') for x in tr]),
                'text_confidence': unique_join([x.get('confidence') for x in tr]),
                'text_review_required': unique_join([x.get('review_required') for x in tr]),
                'text_matching_method': unique_join([x.get('matching_method') for x in tr]),
                'combined_iscc_nbs_std_name': combined_name,
                'combined_iscc_nbs_std_hex': combined_hex,
                'color_sources_present': '|'.join(x for x, present in [('image', bool(ir)), ('text', bool(tr))] if present),
            }
            output_rows.append({field: row.get(field, '') for field in output_fields})

    with output_path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(output_rows)
    print({
        'platform': platform,
        'image_source_rows': len(image_rows),
        'text_source_rows': len(text_rows),
        'combined_rows': len(output_rows),
        'rows_with_image_and_text_color': sum(1 for r in output_rows if r['color_sources_present'] == 'image|text'),
        'output': str(output_path),
    })

build_instagram()
build_x()
