import fs from 'node:fs/promises';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const base = process.cwd();
const input = `${base}/Vogue - scrapped data - image_to_text_conversion_v5_hueaware_iscc_nbs.csv`;
const output = `${base}/Vogue - scrapped data - image_to_text_conversion_v5_hueaware_iscc_nbs.xlsx`;

function parseCsv(text) {
  const rows = []; let row = [], cell = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) { if (ch === '"' && text[i + 1] === '"') { cell += '"'; i++; } else if (ch === '"') quoted = false; else cell += ch; }
    else if (ch === '"') quoted = true;
    else if (ch === ',') { row.push(cell); cell = ''; }
    else if (ch === '\n') { row.push(cell.replace(/\r$/, '')); rows.push(row); row = []; cell = ''; }
    else cell += ch;
  }
  if (cell.length || row.length) { row.push(cell); rows.push(row); }
  return rows;
}
function col(n) { let s = ''; while (n >= 0) { s = String.fromCharCode(n % 26 + 65) + s; n = Math.floor(n / 26) - 1; } return s; }

const parsed = parseCsv(await fs.readFile(input, 'utf8'));
const headers = parsed[0].map(x => x.replace(/^\uFEFF/, ''));
const numeric = new Set(['year', 'media_index', 'image_width', 'image_height', 'color_rank', 'project_delta_e', 'proportion', 'iscc_nbs_delta_e_2000', 'garment_coverage']);
const values = [headers, ...parsed.slice(1).filter(r => r.length === headers.length).map(r => r.map((v, i) => numeric.has(headers[i]) && v !== '' && !Number.isNaN(Number(v)) ? Number(v) : v))];

const wb = Workbook.create();
const sh = wb.worksheets.add('Project ISCC-NBS Mapping');
sh.showGridLines = false;
sh.getRangeByIndexes(0, 0, values.length, headers.length).values = values;
sh.getRangeByIndexes(0, 0, 1, headers.length).format = { fill: '#1F4E78', font: { name: 'Arial', size: 9, bold: true, color: '#FFFFFF' }, wrapText: true, horizontalAlignment: 'center', verticalAlignment: 'center' };
sh.getRangeByIndexes(1, 0, values.length - 1, headers.length).format = { font: { name: 'Arial', size: 9, color: '#1F2937' }, verticalAlignment: 'center' };
sh.getRangeByIndexes(0, 0, values.length, headers.length).format.rowHeight = 18;
sh.getRangeByIndexes(0, 0, 1, headers.length).format.rowHeight = 36;
for (let i = 0; i < headers.length; i++) sh.getRangeByIndexes(0, i, values.length, 1).format.columnWidth = Math.min(55, Math.max(14, headers[i].length + 2));
sh.getRange(`S2:S${values.length}`).format.numberFormat = '0.0000';
sh.getRange(`W2:W${values.length}`).format.numberFormat = '0.0000';
sh.freezePanes.freezeRows(1);
sh.tables.add(`A1:${col(headers.length - 1)}${values.length}`, true, 'VogueProjectISCCNBSMapping');
wb.recalculate();
const check = await wb.inspect({ kind: 'table', sheetId: 'Project ISCC-NBS Mapping', range: `A1:${col(Math.min(headers.length - 1, 12))}6`, include: 'values,formulas', tableMaxRows: 6, tableMaxCols: 13, maxChars: 6000 });
console.log(check.ndjson ?? check);
const preview = await wb.render({ sheetName: 'Project ISCC-NBS Mapping', range: `A1:${col(Math.min(headers.length - 1, 12))}12`, scale: 1, format: 'png' });
await fs.writeFile(`${base}/Vogue - scrapped data - image_to_text_conversion_v5_hueaware_iscc_nbs preview.png`, new Uint8Array(await preview.arrayBuffer()));
const out = await SpreadsheetFile.exportXlsx(wb); await out.save(output);
console.log(JSON.stringify({ output, rows: values.length - 1, columns: headers.length }));
