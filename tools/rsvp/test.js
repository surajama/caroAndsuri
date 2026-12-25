const fs=require('fs'),vm=require('vm'),assert=require('assert');
// Minimal stand-in for Google Sheets
class Range{constructor(s,r,c,n=1,m=1){Object.assign(this,{s,r,c,n,m})}
 setValues(v){assert.equal(v.length,this.n);v.forEach((row,i)=>{assert.equal(row.length,this.m);row.forEach((x,j)=>this.s.put(this.r+i,this.c+j,x))});return this}
 setValue(x){this.s.put(this.r,this.c,x);return this} setFormula(x){return this.setValue(x)}
 getValues(){return Array.from({length:this.n},(_,i)=>Array.from({length:this.m},(_,j)=>this.s.cells[this.r+i]?.[this.c+j]??''))}
 setFontWeight(){return this} setBackground(){return this} setNumberFormat(){return this}}
class Sheet{constructor(n){this.n=n;this.cells={};this.formulas=[]}
 put(r,c,x){if(typeof x==='string'){if(x[0]==="'")x=x.slice(1);else if(x[0]==='=')this.formulas.push(x)}(this.cells[r]??={})[c]=x}
 getLastRow(){return Math.max(0,...Object.entries(this.cells).filter(([,r])=>Object.values(r).some(v=>v!=='')).map(([k])=>+k))}
 getRange(r,c,n,m){return typeof r==='string'?new Range(this,+(r.match(/\d+/)||[1])[0],r.charCodeAt(0)-64):new Range(this,r,c,n,m)}
 setName(n){this.n=n;return this} setFrozenRows(){} setColumnWidth(){return this}}
const book={sheets:[new Sheet('Sheet1')],getSheetByName(n){return this.sheets.find(s=>s.n===n)||null},getSheets(){return this.sheets},insertSheet(n){const s=new Sheet(n);this.sheets.push(s);return s}};
const ctx={console:{error(){}},LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},SpreadsheetApp:{getActiveSpreadsheet:()=>book},
 ContentService:{MimeType:{JSON:1},createTextOutput:t=>({t,setMimeType(){return this}})}};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),ctx);
const post=o=>JSON.parse(ctx.doPost({postData:{contents:typeof o==='string'?o:JSON.stringify(o)}}).t).ok;
const A={email:'Ana@x.com',song:'=IMPORTXML("bad")',guests:[{name:'Ana',attending:true,friday:true,saturday:true,sunday:false,dish:'Dish 1',dietary:'nuts'},{name:'=2+2',attending:false,friday:true,dish:'Dish 2',dietary:'x'}]};
assert(post(A));
const R=()=>book.getSheetByName('Replies'),rows=()=>R().getRange(2,1,R().getLastRow()-1,12).getValues();
assert.equal(rows().length,2); assert.deepEqual(rows()[1].slice(1,9),['Current','=2+2','No','No','No','No','','']);
assert.equal(R().formulas.length,0,'guest text must never become a formula');
assert(post({email:'ben@x.com',guests:[{name:'Ben',attending:true,sunday:true,dish:'Dish 3'}]})); assert.equal(rows()[2][7],'','no dish without Saturday');
assert(post({...A,email:'ana@X.com',guests:[A.guests[0]]}));
assert.deepEqual(rows().map(r=>r[1]),['Replaced','Replaced','Current','Current']);
for(const bad of ['nope',{},{email:'x',guests:[{name:'a'}]},{email:'a@b.co',guests:[]},{email:'a@b.co',guests:[{name:' '}]},{email:'a@b.co',guests:Array(13).fill({name:'a'})}]) assert(!post(bad));
assert(post({...A,website:'spam'})); assert.equal(rows().length,4);
assert.deepEqual(book.sheets.map(s=>s.n),['Replies','Totals']); console.log('all checks passed');
