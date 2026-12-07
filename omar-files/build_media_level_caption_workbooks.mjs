import fs from "node:fs/promises";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = process.cwd();

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (ch === '"') quoted = false;
      else field += ch;
    } else if (ch === '"' && field === "") quoted = true;
    else if (ch === ',') { row.push(field); field = ""; }
    else if (ch === '\n') { row.push(field.replace(/\r$/, "")); rows.push(row); row = []; field = ""; }
    else field += ch;
  }
  if (field.length || row.length) { row.push(field); rows.push(row); }
  return rows;
}

function columnName(n) {
  let s = "";
  while (n > 0) { const r = (n - 1) % 26; s = String.fromCharCode(65 + r) + s; n = Math.floor((n - 1) / 26); }
  return s;
}

async function build(csvName, xlsxName, sheetName, color) {
  const inputPath = `${root}/Social_Color_Extractions/Caption_Text_To_Color/${csvName}`;
  const outputPath = `${root}/Social_Color_Extractions/Caption_Text_To_Color/${xlsxName}`;
  const rows = parseCsv(await fs.readFile(inputPath, "utf8"));
  const headers = rows[0].map((x, i) => i === 0 ? x.replace(/^\uFEFF/, "") : x);
  const lastCol = columnName(headers.length);
  const workbook = Workbook.create();
  const sheet = workbook.worksheets.add(sheetName);
  sheet.showGridLines = false;
  sheet.tabColor = color;
  sheet.getRange(`A1:${lastCol}1`).values = [headers];
  for (let start = 1; start < rows.length; start += 500) {
    const part = rows.slice(start, Math.min(start + 500, rows.length));
    sheet.getRangeByIndexes(start, 0, part.length, headers.length).values = part;
  }
  sheet.getRange(`A1:${lastCol}1`).format = {
    fill: color,
    font: { name: "Arial", size: 10, bold: true, color: "#FFFFFF" },
    wrapText: true,
    verticalAlignment: "center",
  };
  sheet.getRange("A:A").format.columnWidth = 12;
  sheet.getRange("B:B").format.columnWidth = 28;
  sheet.getRange("C:F").format.columnWidth = 18;
  sheet.getRange("G:G").format.columnWidth = 28;
  sheet.getRange("H:" + lastCol).format.columnWidth = 18;
  sheet.getRange(`A1:${lastCol}1`).format.rowHeight = 32;
  sheet.freezePanes.freezeRows(1);
  sheet.freezePanes.freezeColumns(6);
  workbook.recalculate();
  const check = await workbook.inspect({ kind: "table", range: `${sheetName}!A1:${lastCol}4`, include: "values", tableMaxRows: 4, tableMaxCols: 12, maxChars: 7000 });
  console.log(check.ndjson);
  const output = await SpreadsheetFile.exportXlsx(workbook);
  await output.save(outputPath);
  console.log(JSON.stringify({ rows: rows.length - 1, columns: headers.length, output: outputPath }));
}

await build('X - Caption_Text_To_Color - media_level.csv', 'X - Caption_Text_To_Color - media_level.xlsx', 'X - Caption_Text_To_Color_media', '#1F4E78');
await build('Instagram - Caption_Text_To_Color - media_level.csv', 'Instagram - Caption_Text_To_Color - media_level.xlsx', 'Instagram - Caption_Text_To_Color_media', '#C55A11');
