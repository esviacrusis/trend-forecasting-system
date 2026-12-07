import fs from "node:fs/promises";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const folder = `${process.cwd()}/Social_Color_Extractions/Caption_Text_To_Color`;
function parseCsv(text) { const rows=[]; let row=[], cell="", q=false; for(let i=0;i<text.length;i++){const c=text[i]; if(q){if(c==='"'&&text[i+1]==='"'){cell+='"';i++;} else if(c==='"') q=false; else cell+=c;} else if(c==='"') q=true; else if(c===','){row.push(cell);cell='';} else if(c==='\n'){row.push(cell.replace(/\r$/,''));rows.push(row);row=[];cell='';} else cell+=c;} if(cell.length||row.length){row.push(cell);rows.push(row);} return rows; }
function col(n){let s=''; while(n>=0){s=String.fromCharCode(n%26+65)+s;n=Math.floor(n/26)-1;} return s;}
async function build(input, output, sheetName, tableName, color){
  const parsed=parseCsv(await fs.readFile(`${folder}/${input}`, 'utf8'));
  const headers=parsed[0].map(x=>x.replace(/^\uFEFF/,''));
  const values=[headers,...parsed.slice(1).filter(r=>r.length===headers.length)];
  const wb=Workbook.create(); const sh=wb.worksheets.add(sheetName); sh.showGridLines=false; sh.tabColor=color;
  sh.getRangeByIndexes(0,0,values.length,headers.length).values=values;
  sh.getRangeByIndexes(0,0,1,headers.length).format={fill:color,font:{name:'Arial',size:9,bold:true,color:'#FFFFFF'},wrapText:true,horizontalAlignment:'center',verticalAlignment:'center'};
  sh.getRangeByIndexes(1,0,Math.max(1,values.length-1),headers.length).format={font:{name:'Arial',size:9,color:'#1F2937'},verticalAlignment:'center'};
  sh.getRangeByIndexes(0,0,values.length,headers.length).format.rowHeight=18; sh.getRangeByIndexes(0,0,1,headers.length).format.rowHeight=38;
  for(let i=0;i<headers.length;i++) sh.getRangeByIndexes(0,i,values.length,1).format.columnWidth=Math.min(58,Math.max(14,headers[i].length+2));
  sh.freezePanes.freezeRows(1); sh.freezePanes.freezeColumns(Math.min(6,headers.length)); sh.tables.add(`A1:${col(headers.length-1)}${values.length}`,true,tableName); wb.recalculate();
  const out=await SpreadsheetFile.exportXlsx(wb); await out.save(`${folder}/${output}`); console.log(JSON.stringify({output,rows:values.length-1,columns:headers.length}));
}
await build('Instagram - Caption_Text_To_Color - 2023.csv','Instagram - Caption_Text_To_Color - 2023.xlsx','Instagram Caption 2023','InstagramCaption2023','#C55A11');
await build('X - Caption_Text_To_Color - 2023.csv','X - Caption_Text_To_Color - 2023.xlsx','X Caption 2023','XCaption2023','#1F4E78');
await build('Instagram - Caption_Text_To_Color - compiled_2023.csv','Instagram - Caption_Text_To_Color - compiled_2023.xlsx','Instagram Caption Compiled','InstagramCaptionCompiled','#C55A11');
await build('X - Caption_Text_To_Color - compiled_2023.csv','X - Caption_Text_To_Color - compiled_2023.xlsx','X Caption Compiled','XCaptionCompiled','#1F4E78');
await build('Instagram - Caption_Text_To_Color - 2023 - media_level_iscc_nbs.csv','Instagram - Caption_Text_To_Color - 2023 - media_level_iscc_nbs.xlsx','Instagram Caption Media 2023','InstagramCaptionMedia2023','#C55A11');
await build('X - Caption_Text_To_Color - 2023 - media_level_iscc_nbs.csv','X - Caption_Text_To_Color - 2023 - media_level_iscc_nbs.xlsx','X Caption Media 2023','XCaptionMedia2023','#1F4E78');
await build('Instagram - Caption_Text_To_Color - compiled_2023 - media_level_iscc_nbs.csv','Instagram - Caption_Text_To_Color - compiled_2023 - media_level_iscc_nbs.xlsx','Instagram Caption Media Compiled','InstagramCaptionMediaCompiled','#C55A11');
await build('X - Caption_Text_To_Color - compiled_2023 - media_level_iscc_nbs.csv','X - Caption_Text_To_Color - compiled_2023 - media_level_iscc_nbs.xlsx','X Caption Media Compiled','XCaptionMediaCompiled','#1F4E78');
