const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const app=fs.readFileSync('overlay/assets/app.js','utf8');
const valid='/TK-Group/media.php?id='+'a'.repeat(40),invalid='/TK-Group/media.php?id=abc';
async function run(content) {
 const photo={src:'default.webp',alt:'default',removeAttribute(){}},a={href:'#main',textContent:'Export documentation (PDF)'},doc={hidden:true,querySelector:()=>a};
 const document={documentElement:{lang:'en'},querySelector:s=>s==='main img.productimage'?photo:s==='[data-cms-document]'?doc:null,querySelectorAll:()=>[]};
 vm.runInNewContext(app,{document,location:{pathname:'/TK-Group/en/products/wheat-3/',search:''},fetch:async()=>({ok:true,json:async()=>({ok:true,content})})});
 await new Promise(r=>setImmediate(r));
 return {photo,a,doc};
}
(async()=>{
 let r=await run({photo_alt:'Accurate product ALT'});assert.equal(r.photo.src,'default.webp');assert.equal(r.photo.alt,'Accurate product ALT');
 r=await run({document:valid});assert.equal(r.doc.hidden,false);assert.equal(r.a.href,valid);assert.equal(r.a.textContent,'Export documentation (PDF)');
 r=await run({document:valid,document_label:'Custom label',photo:valid,photo_alt:'Custom alt'});assert.equal(r.doc.hidden,false);assert.equal(r.a.textContent,'Custom label');assert.equal(r.photo.src,valid);assert.equal(r.photo.alt,'Custom alt');
 for(const u of [invalid,'https://example.com'+valid,valid+'x',valid+'&other=x',valid+'\n']){r=await run({document:u,photo:u});assert.equal(r.photo.src,'default.webp');assert.equal(r.doc.hidden,true)}
 console.log('PASS: 8 CMS override/URL cases');
})().catch(e=>{console.error(e);process.exit(1)});
