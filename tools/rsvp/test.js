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
 getIndex(){return book.sheets.indexOf(this)+1} setFrozenRows(){} setColumnWidth(){return this}}
const book={sheets:['Welcome','Guest List','Budget'].map(n=>new Sheet(n)),getSheetByName(n){return this.sheets.find(s=>s.n===n)||null},getSheets(){return this.sheets},insertSheet(n,i){assert(!this.getSheetByName(n));const s=new Sheet(n);this.sheets.splice(i,0,s);return s}};
let code='Test Code',broken=false,copyTo=null,mail=[],mailFails=false;
const ctx={console:{error(){}},LockService:{getScriptLock:()=>({waitLock(){},releaseLock(){}})},SpreadsheetApp:{getActiveSpreadsheet:()=>book,flush(){if(broken)throw new Error('Sheets is down')}},
 PropertiesService:{getScriptProperties:()=>({getProperty:n=>({RSVP_PASSCODE:code,RSVP_COPY_TO:copyTo})[n]??null})},
 MailApp:{sendEmail(m){if(mailFails)throw new Error('Too many emails today');mail.push(m)}},
 ContentService:{MimeType:{JSON:1},createTextOutput:t=>({t,setMimeType(){return this}})}};
vm.createContext(ctx);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),ctx);
const send=o=>JSON.parse(ctx.doPost({postData:{contents:typeof o==='string'?o:JSON.stringify(o)}}).t);
const post=o=>send(typeof o==='string'?o:{passcode:'testcode',...o}).ok;
const A={email:'Ana@x.com',song:'=IMPORTXML("bad")',guests:[{name:'Ana',attending:true,starter:'Scallops',main:'Lamb',dessert:'Chocolate',dietary:'nuts'},{name:'=2+2',attending:false,starter:'Pumpkin',dietary:'x'}]};
assert(post(A));
const R=()=>book.getSheetByName('RSVP Replies'),rows=()=>R().getRange(2,1,R().getLastRow()-1,12).getValues();
assert.equal(rows().length,2); assert.deepEqual(rows()[1].slice(1,8),['Current','=2+2','No','','','','']);
assert.equal(R().formulas.length,0,'guest text must never become a formula');
assert(post({email:'ben@x.com',guests:[{name:'Ben',attending:true,starter:'Pumpkin',main:'Turbot',dessert:'Strawberry'}]})); assert.deepEqual(rows()[2].slice(4,7),['Pumpkin','Turbot','Strawberry']);
assert(post({...A,email:'ana@X.com',guests:[A.guests[0]]}));
assert.deepEqual(rows().map(r=>r[1]),['Replaced','Replaced','Current','Current']);
for(const bad of ['nope',{},{email:'x',guests:[{name:'a'}]},{email:'a@b.co',guests:[]},{email:'a@b.co',guests:[{name:' '}]},{email:'a@b.co',guests:Array(7).fill({name:'a'})},{email:'a@b.co',guests:[{name:'a',attending:true}]},{email:'a@b.co',guests:[{name:'a',attending:true,starter:'Scallops',main:'Lamb'}]}]) assert(!post(bad));
assert(post({email:'six@b.co',guests:Array(6).fill({name:'a',attending:false})})); assert.equal(rows().length,10);
// Every refusal says why, and saves nothing
for(const wrong of [undefined,'','wrong','testcode1',['x'],{}]) assert.deepEqual(send({...A,passcode:wrong}),{ok:false,error:'passcode'});
assert.deepEqual(send('nope'),{ok:false,error:'invalid'}); assert.deepEqual(send('null'),{ok:false,error:'invalid'}); assert.deepEqual(send({passcode:'testcode',email:'x'}),{ok:false,error:'invalid'});
code=null; for(const any of ['','testcode',undefined]) assert.deepEqual(send({...A,passcode:any}),{ok:false,error:'server'},'no passcode set must never mean open to all'); assert(/RSVP_PASSCODE/.test(ctx.doGet().t));
code='Test Code'; assert(/connected/.test(ctx.doGet().t)); assert.equal(rows().length,10);
broken=true; assert.deepEqual(send({...A,passcode:'testcode'}),{ok:false,error:'server'}); broken=false;
for(const fine of ['TESTCODE',' test code ','Test-Code']) assert(post({...A,passcode:fine}));
assert.deepEqual(book.sheets.map(s=>s.n),['Welcome','Guest List','RSVP Replies','RSVP Totals','Budget']);
assert(['Welcome','Guest List','Budget'].every(n=>!Object.keys(book.getSheetByName(n).cells).length),'the planning tabs must stay untouched');
// The confirmation email
const saved=rows().length; mail=[]; copyTo='us@x.com';
assert.deepEqual(send({passcode:'testcode',email:'Mail@x.com',song:'A & B',guests:[{name:'<b>Eve</b> X',attending:true,starter:'Pumpkin',main:'Aubergine tortelloni',dessert:'Chocolate',dietary:'"nuts"'},{name:'Kid',attending:true,starter:'Children’s menu',main:'Children’s menu',dessert:'Children’s menu'},{name:'Sam',attending:false}]}),{ok:true,emailed:true});
assert.equal(mail.length,1); const m=mail[0]; assert.equal(m.to,'mail@x.com'); assert.equal(m.bcc,'us@x.com');
assert(!m.htmlBody.includes('<b>Eve')&&m.htmlBody.includes('&#60;b&#62;Eve'),'guest text must never become HTML');
for(const t of ['aubergine-tortelloni.png','&#34;nuts&#34;','A &#38; B','Toasting us from afar','Casa de Pilatos']) assert(m.htmlBody.includes(t),t);
assert.equal(m.htmlBody.match(/Children’s menu/g).length,1); assert(!/undefined|null|NaN/.test(m.htmlBody+m.body)); assert(m.body.includes('Main: Aubergine tortelloni'));
for(const [,f] of m.htmlBody.matchAll(/com\/email\/([^"]+)"/g)) assert(fs.existsSync(__dirname+'/../../email/'+f),'missing picture '+f);
assert.deepEqual(rows().slice(saved).map(r=>r[11]),['Sent','','']);
// the subject: one for a party with anyone coming, another when nobody is
{const kept=mail; const subject=(...going)=>{mail=[]; assert(post({email:'subject@x.com',guests:going.map((attending,i)=>({name:'G'+i,attending,starter:'Pumpkin',main:'Turbot',dessert:'Chocolate'}))})); return mail[0].subject};
const stars='Catch you under the Sevilla stars! We have your RSVP.', plain='We have your RSVP.';
assert.equal(subject(true),stars); assert.equal(subject(true,true),stars); assert.equal(subject(true,false),stars); assert.equal(subject(false,true),stars); assert.equal(subject(false),plain); assert.equal(subject(false,false),plain); mail=kept;}
copyTo=null; assert(post({email:'no@x.com',guests:[{name:'Rosa',attending:false}]})); assert(!('bcc' in mail[1])); assert(!mail[1].htmlBody.includes('Pilatos')&&mail[1].body.includes('miss you'));
mailFails=true; assert.deepEqual(send({passcode:'testcode',email:'full@x.com',guests:[{name:'F',attending:false}]}),{ok:true,emailed:false}); assert.equal(rows().at(-1)[11],'Not sent'); mailFails=false;
mail=[]; for(const e of ['a@b.co,c@d.co','a@b.co;c@d.co','A <a@b.co>']) assert.equal(send({passcode:'testcode',email:e,guests:[{name:'a',attending:false}]}).error,'invalid'); assert.equal(send({...A,passcode:'wrong'}).error,'passcode'); assert.equal(mail.length,0,'refused replies never send email');
const long=(n)=>'&'.repeat(n); post({email:'big@x.com',song:long(200),guests:Array(6).fill({name:long(120),attending:true,starter:'Scallops',main:'Lamb',dessert:'Strawberry',dietary:long(500)})}); assert(Buffer.byteLength(mail[0].htmlBody)<100000,'Gmail cuts off emails over 102 KB');
assert.throws(()=>ctx.rsvpTestEmail()); copyTo='us@x.com'; ctx.rsvpTestEmail(); assert.equal(mail[1].to,'us@x.com');
if(process.argv[3]) fs.writeFileSync(process.argv[3],mail[1].htmlBody);
// Shares a project with other code: everything except Google's two entry points must be prefixed
const names=[...fs.readFileSync(process.argv[2],'utf8').matchAll(/^(?:function|const|let|var)\s+(\w+)/gm)].map(m=>m[1]);assert.deepEqual(names.filter(n=>!/^rsvp/i.test(n)),['doPost','doGet']); console.log('all checks passed');
