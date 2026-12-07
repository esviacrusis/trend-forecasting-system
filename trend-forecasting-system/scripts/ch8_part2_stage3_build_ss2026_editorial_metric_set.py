import csv
import sys
from pathlib import Path

import psycopg2
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from config import Config


SOURCE = Path('/Users/eric/Downloads/editorial_ground_truth_ingest_till_2026_pantone_nbs_mapped.xlsx')
ELIGIBLE_OUT = ROOT / 'files/ch8_part2_stage3_ss2026_editorial_metric_eligible_20261206.csv'
AUDIT_OUT = ROOT / 'files/ch8_part2_stage3_ss2026_editorial_linkage_audit_20261206.csv'
PREDICTION_RUN_ID = '674dbba9-0931-49ec-8617-7460703f76e7'


def load_source_rows():
    ws = load_workbook(SOURCE, read_only=True, data_only=True)['Mapped Editorial Colors']
    headers = [cell.value for cell in next(ws.iter_rows())]
    rows = []
    for values in ws.iter_rows(min_row=2, values_only=True):
        row = dict(zip(headers, values))
        if row.get('season_label') == 'SS2026':
            row['normalized_season'] = 'Spring'
            row['normalized_year'] = 2026
            rows.append(row)
    return rows


def main():
    source_rows = load_source_rows()
    conn = psycopg2.connect(**Config.from_env().db_connection_params())
    cur = conn.cursor()
    cur.execute(
        '''SELECT ef.feature_id::text, ef.color_id, ef.season, ef.year, ef.run_id::text,
                  mp.probability_high_impact, mp.predicted_label
           FROM engineered_features ef
           JOIN model_predictions mp
             ON mp.color_id = ef.color_id
            AND mp.season = ef.season
            AND mp.year = ef.year
            AND mp.run_id = %s::uuid
           WHERE ef.season = 'Spring' AND ef.year = 2026''',
        (PREDICTION_RUN_ID,),
    )
    matches = {
        (row[1], row[2], row[3]): {
            'feature_id': row[0],
            'color_id': row[1],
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

    audit_rows = []
    eligible_rows = []
    for source in source_rows:
        key = (source.get('color_id'), source['normalized_season'], source['normalized_year'])
        match = matches.get(key)
        base = {
            'color_id': source.get('color_id'),
            'color_name': source.get('color_name'),
            'season_label': source.get('season_label'),
            'season': source.get('normalized_season'),
            'year': source.get('normalized_year'),
            'editorial_label': source.get('editorial_label'),
            'num_articles': source.get('num_articles'),
            'num_magazines': source.get('num_magazines'),
            'supporting_magazines': source.get('supporting_magazines'),
            'article_dates': source.get('article_dates'),
            'article_urls': source.get('article_urls'),
            'iscc_level3': source.get('iscc_level3'),
            'iscc_level2': source.get('iscc_level2'),
            'iscc_level1': source.get('iscc_level1'),
            'nbs_number': source.get('nbs_number'),
            'nbs_name': source.get('nbs_name'),
            'nbs_hex': source.get('nbs_hex'),
            'nbs_mapping_method': source.get('nbs_mapping_method'),
            'link_method': 'fallback_color_id_season_year',
            'link_status': 'matched' if match else 'unmatched',
        }
        if match:
            row = {**base, **match}
            eligible_rows.append(row)
            audit_rows.append(row)
        else:
            audit_rows.append(base)

    columns = [
        'feature_id', 'feature_run_id', 'prediction_run_id', 'color_id', 'color_name',
        'season_label', 'season', 'year', 'probability_high_impact', 'predicted_label',
        'editorial_label', 'num_articles', 'num_magazines', 'supporting_magazines',
        'article_dates', 'article_urls', 'iscc_level3', 'iscc_level2', 'iscc_level1',
        'nbs_number', 'nbs_name', 'nbs_hex', 'nbs_mapping_method', 'link_method', 'link_status'
    ]
    for path, rows in [(ELIGIBLE_OUT, eligible_rows), (AUDIT_OUT, audit_rows)]:
        with path.open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(rows)

    positives = sum(int(row['editorial_label']) == 1 for row in eligible_rows)
    negatives = sum(int(row['editorial_label']) == 0 for row in eligible_rows)
    print(f'eligible_rows={len(eligible_rows)} positives={positives} negatives={negatives}')
    print(f'unmatched_rows={len(source_rows) - len(eligible_rows)}')
    print(f'eligible={ELIGIBLE_OUT}')
    print(f'audit={AUDIT_OUT}')


if __name__ == '__main__':
    main()
