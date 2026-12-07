import fs from 'node:fs/promises';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const base = process.cwd();
const folder = `${base}/Social_Color_Extractions/Caption_Text_To_Color`;
function parseCsv(text) { const rows = []; let row = [], cell = '', q = false; for (let i=0;i<text.length;i++){const c=text[i]; if(q){if(c==='"'&&text[i+1]==='"'){cell+='"';i++;} else if(c==='"')q=false; else cell+=c;} else if(c==='"')q=true; else if(c===','){row.push(cell);cell='';} else if(c==='\n'){row.push(cell.replace(/\r$/,''));rows.push(row);row=[];cell='';} else cell+=c;} if(cell.length||row.length){row.push(cell);rows.push(row);} return rows; }
function col(n){let s='';while(n>=0){s=String.fromCharCode(n%26+65)+s;n=Math.floor(n/26)-1;}return s;}
const numeric = new Set(['media_count','match_weight','match_confidence','iscc_nbs_delta_e_2000']);
async function build(inputName, outputName, sheetName, tableName){
  const parsed = parseCsv(await fs.readFile(`${folder}/${inputName}`, 'utf8'));
  const headers = parsed[0].map(x=>x.replace(/^\uFEFF/,''));
  const values=[headers,...parsed.slice(1).filter(r=>r.length===headers.length).map(r=>r.map((v,i)=>numeric.has(headers[i])&&v!==''&&!Number.isNaN(Number(v))?Number(v):v))];
  const wb=Workbook.create(); const sh=wb.worksheets.add(sheetName); sh.showGridLines=false;
  sh.getRangeByIndexes(0,0,values.length,headers.length).values=values;
  sh.getRangeByIndexes(0,0,1,headers.length).format={fill:'#1F4E78',font:{name:'Arial',size:9,bold:true,color:'#FFFFFF'},wrapText:true,horizontalAlignment:'center',verticalAlignment:'center'};
  sh.getRangeByIndexes(1,0,values.length-1,headers.length).format={font:{name:'Arial',size:9,color:'#1F2937'},verticalAlignment:'center'};
  sh.getRangeByIndexes(0,0,values.length,headers.length).format.rowHeight=18; sh.getRangeByIndexes(0,0,1,headers.length).format.rowHeight=38;
  for(let i=0;i<headers.length;i++) sh.getRangeByIndexes(0,i,values.length,1).format.columnWidth=Math.min(58,Math.max(14,headers[i].length+2));
  sh.freezePanes.freezeRows(1); sh.freezePanes.freezeColumns(5); sh.tables.add(`A1:${col(headers.length-1)}${values.length}`,true,tableName); wb.recalculate();
  const check=await wb.inspect({kind:'table',sheetId:sheetName,range:`A1:${col(Math.min(headers.length-1,12))}6`,include:'values,formulas',tableMaxRows:6,tableMaxCols:13,maxChars:6000}); console.log(check.ndjson??check);
  const preview=await wb.render({sheetName,range:`A1:${col(Math.min(headers.length-1,12))}12`,scale:1,format:'png'}); await fs.writeFile(`${folder}/${outputName.replace('.xlsx',' preview.png')}`,new Uint8Array(await preview.arrayBuffer()));
  const out=await SpreadsheetFile.exportXlsx(wb); await out.save(`${folder}/${outputName}`); console.log(JSON.stringify({output:`${folder}/${outputName}`,rows:values.length-1,columns:headers.length}));
}
await build('Instagram - Caption_Text_To_Color.csv','Instagram - Caption_Text_To_Color.xlsx','Instagram Caption Text Color','InstagramCaptionTextColor');
