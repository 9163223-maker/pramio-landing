// Controlled slow/unknown response injection, then a real local request/readback.
const assert=require('node:assert/strict');
const {chromium,webkit}=require('playwright');
const engine=process.env.TK_QA_ENGINE||'chromium';
const base=process.env.TK_QA_BASE||'http://127.0.0.1:8765/TK-Group/';
if(!/^http:\/\/(127\.0\.0\.1|localhost):\d+\/TK-Group\/$/.test(base))throw Error('Local test only');
(async()=>{
 const b=await ({chromium,webkit})[engine].launch(engine==='chromium'?{headless:true,args:['--no-sandbox','--disable-dev-shm-usage']}:{headless:true});const passed=[];
 try{
  for(const lang of ['en','ru','fa','hi','id','vi','ar']){
   const p=await b.newPage({viewport:{width:390,height:844}});let pending;try{
    await p.clock.install();await p.goto(base+lang+'/rfq/?product=whole-coriander&market=india');
    const vals={volume:'23',destination:'Mundra',company:'QA local fixture',name:'QA test',country:'India',email:'qa-resilience@example.test'};
    for(const [n,v] of Object.entries(vals))await p.locator(`[name="${n}"]`).fill(v);await p.locator('[name=consent]').check();
    const form=p.locator('form[data-rfq]'),btn=form.locator('button[type=submit]'),status=form.locator('.status-msg');const expectedPending=await form.getAttribute('data-pending'),expectedUnknown=await form.getAttribute('data-unconfirmed');
    await p.route('**/api.php',r=>{pending=r});await btn.click();
    await p.waitForFunction(()=>document.querySelector('button[aria-busy=true]')?.disabled===true);
    assert.equal(await status.innerText(),expectedPending,lang+' pending copy');
    await p.clock.fastForward(10000);assert.equal(await status.innerText(),expectedPending);assert.equal(await btn.isDisabled(),true);
    await p.clock.fastForward(36000);await p.waitForFunction(()=>!document.querySelector('form[data-rfq] button[type=submit]').disabled);
    assert.equal(await status.innerText(),expectedUnknown,lang+' unconfirmed copy');assert.equal(await btn.getAttribute('aria-busy'),null);
    for(const [n,v] of Object.entries(vals))assert.equal(await p.locator(`[name="${n}"]`).inputValue(),v,lang+' form retention');
    assert.equal(await p.locator('[name=consent]').isChecked(),true);
    if(pending)await pending.abort().catch(()=>{});await p.unroute('**/api.php');
    // Only one real HTTP submission per engine for the new test; normal seven-language submissions are covered separately.
    if(lang==='en'){
      const registered=p.waitForResponse(r=>r.url().endsWith('/api.php')&&r.request().method()==='POST');await btn.click();const r=await registered;assert.equal(r.status(),201);const d=await r.json();assert.match(d.reference,/^RFQ-/);await p.waitForFunction(()=>document.querySelector('.status-msg').classList.contains('success'));assert.ok((await status.innerText()).includes(d.reference));assert.equal(await btn.isEnabled(),true);
    }
    passed.push({lang,pending:true,timeout:true,retained:true,retry:lang==='en'?'HTTP201':'covered separately'});
   }finally{await p.close()}
  }
 }finally{await b.close()}
 console.log(JSON.stringify({engine,pass:passed.length,passed},null,2));
})().catch(e=>{console.error(e);process.exit(1)});
