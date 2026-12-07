import csv
import sys
from collections import defaultdict
from pathlib import Path

import psycopg2
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import Config


SOURCE = Path('/Users/eric/Downloads/editorial_ground_truth_ingest_till_2026_pantone_nbs_mapped.xlsx')
ELIGIBLE_OUT = ROOT / 'files/ch8_part2_stage3_ss2026_editorial_nbs_metric_eligible_20261206.csv'
AUDIT_OUT = ROOT / 'files/ch8_part2_stage3_ss2026_editorial_nbs_linkage_audit_20261206.csv'
PREDICTION_RUN_ID = '674dbba9-0931-49ec-8617-7460703f76e7'


def normalize(value):
    return ' '.join(str(value or '').lower().replace('-', ' ').split())


def as_int(value):
    try:
        return int(str(value).strip()) if value not in (None, '') else None
    except (TypeError, ValueError):
        return None


def load_source_rows():
    ws = load_workbook(SOURCE, read_only=True, data_only=True)['Mapped Editorial Colors']
    headers = [cell.value for cell in next(ws.iter_rows())]
    return [
        dict(zip(headers, values))
        for values in ws.iter_rows(min_row=2, values_only=True)
        if dict(zip(headers, values)).get('season_label') == 'SS2026'
    ]


def main():
    source_rows = load_source_rows()
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    cur = conn.cursor()
    cur.execute(
        '''SELECT color_id, iscc_nbs_number, iscc_nbs_level3, iscc_nbs_level2,
                  iscc_nbs_level1, color_name
           FROM colors
           WHERE iscc_nbs_number IS NOT NULL'''
    )
    colors = cur.fetchall()
    by_number = {row[1]: row for row in colors}
    by_name = defaultdict(list)
    for row in colors:
        by_name[normalize(row[2])].append(row)

    cur.execute(
        '''SELECT ef.feature_id::text, ef.color_id, ef.season, ef.year,
                  ef.run_id::text, mp.probability_high_impact,
                  mp.predicted_label
           FROM engineered_features ef
           JOIN model_predictions mp
             ON mp.color_id = ef.color_id
            AND mp.season = ef.season
            AND mp.year = ef.year
            AND mp.run_id = %s::uuid
           WHERE ef.season = 'Spring' AND ef.year = 2026''',
        (PREDICTION_RUN_ID,),
    )
    predictions = {
        row[1]: {
            'feature_id': row[0],
            'canonical_color_id': row[1],
            'season': row[2],
            'year': row[3],
            'feature_run_id': row[4],
            'prediction_run_id': PREDICTION_RUN_ID,
            'probability_high_impact': row[5],
            'predicted_label': row[6],
        }
        for row in cur.fetchall()
    }
    conn.close()

    groups = defaultdict(list)
    unresolved = []
    for source in source_rows:
        nbs_number = as_int(source.get('nbs_number'))
        color = by_number.get(nbs_number) if nbs_number is not None else None
        if color is None:
            name_hits = by_name.get(normalize(source.get('nbs_name')), [])
            color = name_hits[0] if len(name_hits) == 1 else None
        if color is None:
            unresolved.append(source)
            continue
        groups[color[0]].append((source, color))

    audit_rows = []
    eligible_rows = []
    for canonical_color_id, items in sorted(groups.items()):
        source, color = items[0]
        labels = sorted(set(int(item[0]['editorial_label']) for item in items if item[0].get('editorial_label') is not None))
        conflict = len(labels) > 1
        pred = predictions.get(canonical_color_id)
        aliases = sorted({str(item[0].get('color_name') or '') for item in items})
        urls = sorted({str(item[0].get('article_urls') or '') for item in items if item[0].get('article_urls')})
        row = {
            'feature_id': pred['feature_id'] if pred else '',
            'feature_run_id': pred['feature_run_id'] if pred else '',
            'prediction_run_id': pred['prediction_run_id'] if pred else PREDICTION_RUN_ID,
            'canonical_color_id': canonical_color_id,
            'canonical_color_name': color[5],
            'nbs_number': color[1],
            'nbs_name': color[2],
            'nbs_level2': color[3],
            'nbs_level1': color[4],
            'source_color_ids': ','.join(str(item[0].get('color_id')) for item in items),
            'source_color_names': '; '.join(aliases),
            'source_row_count': len(items),
            'source_article_urls': ' | '.join(urls),
            'editorial_label': '' if conflict else labels[0],
            'label_status': 'conflicting_null' if conflict else 'approved_binary',
            'probability_high_impact': pred['probability_high_impact'] if pred else '',
            'predicted_label': pred['predicted_label'] if pred else '',
            'link_method': 'nbs_number_or_unique_nbs_level3_name',
            'link_status': 'conflict' if conflict else ('matched' if pred else 'no_prediction'),
        }
        audit_rows.append(row)
        if not conflict and pred is not None:
            eligible_rows.append(row)

    columns = [
        'feature_id', 'feature_run_id', 'prediction_run_id', 'canonical_color_id',
        'canonical_color_name', 'nbs_number', 'nbs_name', 'nbs_level2', 'nbs_level1',
        'source_color_ids', 'source_color_names', 'source_row_count',
        'source_article_urls', 'editorial_label', 'label_status',
        'probability_high_impact', 'predicted_label', 'link_method', 'link_status'
    ]
    for path, rows in [(ELIGIBLE_OUT, eligible_rows), (AUDIT_OUT, audit_rows)]:
        with path.open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(rows)

    print(f'source_rows={len(source_rows)} canonical_groups={len(groups)}')
    print(f'eligible_rows={len(eligible_rows)} positives={sum(r["editorial_label"] == 1 for r in eligible_rows)} negatives={sum(r["editorial_label"] == 0 for r in eligible_rows)}')
    print(f'conflicting_groups={sum(r["label_status"] == "conflicting_null" for r in audit_rows)} unresolved_rows={len(unresolved)}')
    print(f'eligible={ELIGIBLE_OUT}')
    print(f'audit={AUDIT_OUT}')


if __name__ == '__main__':
    main()
