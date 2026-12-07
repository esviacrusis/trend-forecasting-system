import fs from "node:fs/promises";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = process.cwd();
const inputPath = `${root}/Social_Color_Extractions/Color_Ext_Pipeline/X_Images_Color_Ext.csv`;
const outputPath = `${root}/Social_Color_Extractions/Color_Ext_Pipeline/X_Images_Color_Ext.xlsx`;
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

const csv = await fs.readFile(inputPath, "utf8");
const rows = parseCsv(csv);
const headers = rows[0].map((x, i) => i === 0 ? x.replace(/^\uFEFF/, "") : x);
const workbook = Workbook.create();
const sheet = workbook.worksheets.add("X_Images_Color_Ext");
sheet.showGridLines = false;
sheet.tabColor = "#1F4E78";

const lastRow = rows.length;
const lastCol = "AC";
sheet.getRange(`A1:${lastCol}1`).values = [headers];
for (let start = 1; start < rows.length; start += 500) {
  const part = rows.slice(start, Math.min(start + 500, rows.length));
  sheet.getRangeByIndexes(start, 0, part.length, headers.length).values = part;
}
sheet.getRange(`A1:${lastCol}1`).format = {
  fill: "#1F4E78",
  font: { name: "Arial", size: 10, bold: true, color: "#FFFFFF" },
  wrapText: true,
  verticalAlignment: "center",
};
sheet.getRange("A:A").format.columnWidth = 18;
sheet.getRange("B:B").format.columnWidth = 12;
sheet.getRange("C:C").format.columnWidth = 20;
sheet.getRange("D:F").format.columnWidth = 18;
sheet.getRange("G:G").format.columnWidth = 20;
sheet.getRange("H:AC").format.columnWidth = 18;
sheet.getRange(`A1:${lastCol}1`).format.rowHeight = 32;
sheet.freezePanes.freezeRows(1);
sheet.freezePanes.freezeColumns(6);
workbook.recalculate();
const check = await workbook.inspect({ kind: "table", range: `X_Images_Color_Ext!A1:${lastCol}6`, include: "values", tableMaxRows: 6, tableMaxCols: 12, maxChars: 4000 });
console.log(check.ndjson);
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);
console.log(JSON.stringify({ rows: lastRow - 1, columns: headers.length, output: outputPath }));
