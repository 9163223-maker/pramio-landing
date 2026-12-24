const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const app=fs.readFileSync('TK-Group/assets/app.js','utf8');
const start=app.indexOf('// Static-host compatibility only:');
const end=app.indexOf('\n})();',start)+6;
assert.ok(start>=0&&end>start);
const code=app.slice(start,end);
const supplied=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
async function run(payload,serverRendered=false){
 const node=()=>({hidden:true,textContent:'original',src:'static.webp',alt:'original ALT',removed:[],removeAttribute(k){this.removed.push(k)},setAttribute(k,v){this[k]=v}});
 const slots=Object.fromEntries(['title','description','spec_0','photo','document','route_note'].map(k=>[k,node()]));
 const anchor=node();anchor.href='#main';anchor.textContent='Default PDF';slots.document.querySelector=()=>anchor;
 const metas={'meta[property="og:title"]':node(),'meta[name="description"]':node(),'meta[property="og:description"]':node()};
 const document={documentElement:{lang:'en',dataset:serverRendered?{cmsRendered:'1'}:{}},title:'original'};
 const q=(s,p)=>{if(p&&s==='a')return p.querySelector(s);if(s.startsWith('img[data-cms-field='))return slots.photo;const m=s.match(/^\[data-cms-field="([^"]+)"\]$/);return m?slots[m[1]]:metas[s]};
 let calls=0;vm.runInNewContext(code,{document,q,location:{pathname:'/TK-Group/en/products/wheat-3/'},fetch:()=>{calls++;return Promise.resolve({ok:true,json:()=>Promise.resolve(payload)})}});
 await new Promise(r=>setImmediate(r));return {slots,document,metas,anchor,calls};
}
(async()=>{
 let x=await run(supplied);
 assert.equal(x.calls,1);assert.equal(x.slots.title.textContent,'QA H1 <script>alert(1)</script>');assert.equal(x.slots.description.textContent,'QA lead & "quote"');assert.equal(x.slots.spec_0.textContent,'QA spec <b>data</b>');
 assert.equal(x.document.title,'QA SEO <script>alert(2)</script>');assert.equal(x.metas['meta[property="og:title"]'].content,x.document.title);
 assert.equal(x.slots.photo.alt,'QA ALT "quoted"');assert.match(x.slots.photo.src,/^\/TK-Group\/media.php\?id=[a-f0-9]{40}$/);assert.deepEqual(x.slots.photo.removed,['srcset','sizes']);
 assert.equal(x.slots.document.hidden,false);assert.equal(x.anchor.textContent,'QA PDF & details');assert.match(x.anchor.href,/^\/TK-Group\/media.php\?id=[a-f0-9]{40}$/);
 x=await run(supplied,true);assert.equal(x.calls,0);
 x=await run({ok:true,patches:[{slot:'photo',src:'https://example.invalid/a'},{slot:'document',href:'/TK-Group/media.php?id=bad'},{slot:'title"><script',text:'invalid'}]});
 assert.equal(x.slots.photo.src,'static.webp');assert.equal(x.slots.document.hidden,true);assert.equal(x.slots.title.textContent,'original');
 x=await run({ok:true,patches:[{slot:'document',href:'/TK-Group/media.php?id='+'a'.repeat(40)}]});assert.equal(x.anchor.textContent,'Default PDF');assert.equal(x.slots.document.hidden,false);
 console.log('CMS shared-plan static-host JS fallback/skip/URL safety PASS');
})().catch(e=>{console.error(e);process.exit(1)});
