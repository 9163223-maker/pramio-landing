// Actual local commercial-context integration: isolate SQLite per locale and viewport; no external delivery.
const fs=require('fs'),path=require('path'),os=require('os'),crypto=require('crypto'),{spawn,execFileSync}=require('child_process'),{chromium,webkit}=require(process.env.TK_PLAYWRIGHT_MODULE||'playwright');
const engine=process.env.TK_QA_ENGINE||'chromium',port=Number(process.env.TK_QA_PORT||8805),root=process.cwd();
if(!['chromium','webkit'].includes(engine)||!Number.isInteger(port)||port<1024||port>65535)throw Error('Invalid local QA configuration');
const base='http://127.0.0.1:'+port+'/TK-Group/',dir=process.env.TK_QA_DIR||'qa-commercial-context-'+engine;
fs.mkdirSync(dir,{recursive:true});
const fingerprint=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,'TK-Group/ops/manifest.json'))).digest('hex');
const allowed=['en','ru','fa','hi','id','vi','ar'],locales=process.env.TK_QA_LANG?process.env.TK_QA_LANG.split(','):allowed;
if(!locales.length||locales.some(l=>!allowed.includes(l))||new Set(locales).size!==locales.length)throw Error('Invalid language shard');
const widths=[320,390,1440],expectedProfiles=locales.length*widths.length;
const results=[];
function assert(v,m){if(!v)throw Error(m)}
async function scenario(browser,lang,width){
 const privateDir=fs.mkdtempSync(path.join(os.tmpdir(),'tk-r006-local-'));
 const php=spawn('php',['-S','127.0.0.1:'+port,'-t','.', 'source/qa_router.php'],{cwd:root,env:{...process.env,TK_PRIVATE_DIR:privateDir,TK_MANAGER_EMAIL:'',TK_FROM_EMAIL:''},stdio:['ignore','ignore','ignore']});
 const ctx=await browser.newContext({viewport:{width,height:width===1440?900:844},...(width!==1440?{isMobile:true,hasTouch:true,deviceScaleFactor:2}:{}),reducedMotion:'reduce'});
 const page=await ctx.newPage(),row={lang,width,engine,errors:[],cta:[]};
 const target=lang==='en'?'ar':'en',pathTo=(l,r)=>'/TK-Group/'+l+'/'+r+'/';
 const go=async(r,l=lang)=>{const response=await page.goto(base+l+'/'+r+'/',{waitUntil:'domcontentloaded'});assert(response?.status()===200,'Navigation '+r+' '+response?.status());await page.evaluate(async()=>await document.fonts.ready)};
 const readForm=()=>page.locator('form[data-rfq]').first().evaluate(f=>Object.fromEntries(['product','source','country','destination','market_context'].map(n=>[n,f.elements[n]?.value])));
 async function step(name,fn){try{await fn();row[name+'Pass']=true}catch(e){row[name+'Pass']=false;row.errors.push({step:name,error:String(e)})}}
 const shot=async name=>{if(['en','ru','fa','ar'].includes(lang)&&[320,1440].includes(width))await page.screenshot({path:path.join(dir,[lang,width,name].join('-')+'.png')});}
 try{
  let ready=false;for(let i=0;i<30;i++){try{ready=(await page.request.get(base+lang+'/')).ok();if(ready)break}catch{}await new Promise(r=>setTimeout(r,100))}assert(ready,'Disposable renderer unavailable');
  await step('selector',async()=>{
   await go('products/wheat-3');
   row.selector=await page.evaluate(()=>{
    const rect=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
    const shown=e=>{if(!e)return false;const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'};
    const s=document.querySelector('.lang summary'), label=s.querySelector('.language-label'),name=s.querySelector('.language-name'),short=s.querySelector('.language-short'),globe=s.querySelector('.language-globe');
    const parts=[document.querySelector('.header .brand'),document.querySelector('.header .nav'),document.querySelector('.header .actions')].filter(shown);
    const overlap=[];for(let i=0;i<parts.length;i++)for(let k=i+1;k<parts.length;k++){let a=rect(parts[i]),b=rect(parts[k]);if(Math.min(a.right,b.right)-Math.max(a.x,b.x)>2&&Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y)>2)overlap.push([parts[i].className,parts[k].className])}
    const rtl=document.documentElement.dir,wh=document.documentElement.clientWidth;
    return {rect:rect(s),label:label.innerText,labelShown:shown(label),name:shown(name)?name.innerText:short.innerText,nameVisible:shown(name)||shown(short),globeShown:shown(globe),aria:s.getAttribute('aria-label'),rtl,viewport:wh,scroll:document.documentElement.scrollWidth,overlap,navVisible:shown(document.querySelector('.nav'))};
   });
   const x=row.selector;assert(x.rect.w>=44&&x.rect.h>=44&&x.labelShown&&x.nameVisible&&x.globeShown&&x.aria===null&&x.rect.x>=-1&&x.rect.right<=width+1&&!x.overlap.length&&x.scroll<=x.viewport+1&&x.rtl===(['fa','ar'].includes(lang)?'rtl':'ltr'),'Selector/RTL/overlap '+JSON.stringify(x));
   await page.locator('.lang summary').click();
   row.menu=await page.evaluate(()=>{
    const d=document.querySelector('.lang'),list=d.querySelector('.lang-list'),r=list.getBoundingClientRect(),wh=document.documentElement.clientWidth;
    const a=[...list.querySelectorAll('a[data-lang]')].map(e=>{const b=e.getBoundingClientRect();return {lang:e.dataset.lang,text:e.innerText.trim(),height:b.height,aria:e.getAttribute('aria-current'),x:b.x,right:b.right}});
    return {open:d.open,viewport:wh,left:r.left,right:r.right,scrollHeight:list.scrollHeight,clientHeight:list.clientHeight,entries:a,headerScroll:document.documentElement.scrollWidth}
   });
   const y=row.menu;assert(y.open&&y.entries.length===7&&new Set(y.entries.map(x=>x.lang)).size===7&&y.entries.filter(x=>x.aria==='page').length===1&&y.entries.find(x=>x.aria==='page')?.lang===lang&&y.left>=-1&&y.right<=width+1&&y.entries.every(x=>x.height>=43&&x.x>=-1&&x.right<=width+1)&&y.headerScroll<=y.viewport+1,'Dropdown visibility '+JSON.stringify(y));
   await shot('selector-open');
   await page.keyboard.press('Escape');assert(!await page.locator('.lang').evaluate(e=>e.open),'Escape did not close selector');
  });
  await step('product_ctas',async()=>{
   for(const type of ['header_or_drawer','main_top','main_bottom','footer']){
    await go('products/wheat-3');
    const urls=await page.locator('a[href*="/rfq/"]').evaluateAll(es=>es.map(e=>e.getAttribute('href')));
    assert(urls.length===5&&urls.every(h=>{const u=new URL(h,base);return u.searchParams.get('product')==='wheat-3'&&u.searchParams.get('source')==='products/wheat-3'}),'Static product CTA lost context: '+urls.join(','));
    let a;
    if(type==='header_or_drawer'){
     if(width!==1440){await page.locator('.mobile-toggle').click();a=page.locator('.nav .nav-quote')}
     else a=page.locator('header .actions a[href*="/rfq/"]');
    }else if(type==='footer')a=page.locator('footer a[href*="/rfq/"]').first();
    else a=type==='main_top'?page.locator('main a[href*="/rfq/"]').first():page.locator('main a[href*="/rfq/"]').last();
    const link=await a.getAttribute('href');assert(await a.isVisible(),'CTA not visible '+type);
    await Promise.all([page.waitForURL(u=>u.pathname===pathTo(lang,'rfq'),{waitUntil:'domcontentloaded'}),a.click()]);
    const readback=await readForm();const ok=readback.product==='wheat-3'&&readback.source==='products/wheat-3';
    row.cta.push({type,link,readback,pass:ok});assert(ok,'Actual RFQ prefill '+type+' '+JSON.stringify(readback));
   }
  });
  await step('market_product_context',async()=>{
   await go('markets/india');
   const a=page.locator('main a[href*="/products/"][href*="market=india"]').first();
   const u=new URL(await a.getAttribute('href'),base),sku=u.pathname.replace(/\/$/,'').split('/').pop();
   assert(u.searchParams.get('market')==='india'&&u.searchParams.get('source')==='markets/india','market product link context');
   await Promise.all([page.waitForURL(x=>x.pathname===pathTo(lang,'products/'+sku)),a.click()]);
   const quote=page.locator('main a[href*="/rfq/"]').first(),q=new URL(await quote.getAttribute('href'),base);
   assert(q.searchParams.get('market')==='india'&&q.searchParams.get('product')===sku&&q.searchParams.get('source')==='products/'+sku,'market product CTA context');
   await Promise.all([page.waitForURL(x=>x.pathname===pathTo(lang,'rfq')),quote.click()]);
   const form=await readForm();
   assert(form.product===sku&&form.source==='products/'+sku&&form.market_context==='india'&&!form.country&&!form.destination&&await page.locator('[data-rfq-market-context]').isVisible(),'market product RFQ readback');
   row.marketProduct={sku,form};
  });
  await step('language_query_submit',async()=>{
   await page.goto(base+lang+'/rfq/?product=wheat-3&market=india&source=products%2Fwheat-3&locale=xx#main',{waitUntil:'domcontentloaded'});
   row.beforeLanguage=await readForm();assert(row.beforeLanguage.market_context==='india'&&!row.beforeLanguage.country&&!row.beforeLanguage.destination&&await page.locator('[data-rfq-market-context]').isVisible(),'market context must not infer destination');
   await page.locator('.lang summary').click();
   const a=page.locator('a[data-lang="'+target+'"]');await Promise.all([page.waitForURL(u=>u.pathname===pathTo(target,'rfq'),{waitUntil:'domcontentloaded'}),a.click()]);
   const u=new URL(page.url());const readback=await readForm();
   row.language={target,url:u.href,storage:await page.evaluate(()=>localStorage.getItem('tkgroup_lang')),readback,dir:await page.locator('html').getAttribute('dir')};
   assert(u.searchParams.get('product')==='wheat-3'&&u.searchParams.get('market')==='india'&&u.searchParams.get('source')==='products/wheat-3'&&!u.searchParams.has('locale')&&u.hash==='#main'&&row.language.storage===target&&readback.product==='wheat-3'&&readback.source==='products/wheat-3'&&readback.market_context==='india'&&!readback.country&&!readback.destination&&row.language.dir===(target==='ar'?'rtl':'ltr'),'Manual switch lost context '+JSON.stringify(row.language));
   const f=page.locator('form[data-rfq]').first();
   for(const [k,v] of Object.entries({company:'R006 QA',name:'Disposable Buyer',country:'Test buyer country',email:'r006-'+lang+'-'+width+'@example.test',volume:'22',destination:'Mundra'}))await f.locator('[name='+k+']').fill(v);
   await f.locator('[name=consent]').check();
   const [r]=await Promise.all([page.waitForResponse(r=>r.url().endsWith('/api.php')&&r.request().method()==='POST'),f.locator('[type=submit]').click()]);
   const body=await r.json();assert(r.status()===201&&body.ok&&/^RFQ-/.test(body.reference),'Real RFQ failed '+JSON.stringify(body));
   await f.locator('.status-msg.success').waitFor();
   const record=JSON.parse(execFileSync('php',['-r','$d=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");echo json_encode($d->query("SELECT reference,kind,language,source,payload FROM requests")->fetchAll(PDO::FETCH_ASSOC));'],{env:{...process.env,TK_PRIVATE_DIR:privateDir},encoding:'utf8'}));
   const v=record.length===1?JSON.parse(record[0].payload):{};
   const db=record.length===1&&record[0].reference===body.reference&&record[0].kind==='buyer'&&record[0].language===target&&record[0].source==='products/wheat-3'&&v.product==='wheat-3'&&v.market_context==='india'&&v.country==='Test buyer country'&&v.destination==='Mundra'&&v.volume==='22';
   row.submission={status:r.status(),reference:body.reference,ui:(await f.locator('.status-msg.success').textContent()).includes(body.reference),databasePass:db,record:record[0]&&{...record[0],payload:v}};
   assert(db&&row.submission.ui,'SQLite readback/visible status missing');
  });
  await step('privacy',async()=>{
   await go('privacy');const text=await page.locator('main').innerText();
   row.privacy={containsIP:text.includes('IP'),containsVPN:text.includes('VPN'),dir:await page.locator('html').getAttribute('dir'),width:await page.evaluate(()=>document.documentElement.clientWidth),scroll:await page.evaluate(()=>document.documentElement.scrollWidth)};
   assert(row.privacy.containsIP&&row.privacy.containsVPN&&row.privacy.dir===(['fa','ar'].includes(lang)?'rtl':'ltr')&&row.privacy.scroll<=row.privacy.width+1,'Privacy disclosure/layout');
   await shot('privacy');
  });
 }catch(e){row.errors.push({step:'scenario',error:String(e)})}
 finally{await ctx.close();php.kill();await new Promise(r=>{if(php.exitCode!==null||php.signalCode!==null)r();else php.once('exit',r)});fs.rmSync(privateDir,{recursive:true,force:true})}
 return row;
}
(async()=>{const b=await (engine==='webkit'?webkit:chromium).launch(engine==='webkit'?{headless:true}:{headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});const version=b.version();try{for(const l of locales)for(const w of widths){
 const row=await scenario(b,l,w);results.push(row);fs.writeFileSync(path.join(dir,'target.partial.json'),JSON.stringify({engine,version,fingerprint,expectedProfiles,selectedLocales:locales,selectedWidths:widths,results},null,2));console.log(l,w,'CTA',row.cta.length,'fails',row.errors);
}}finally{await b.close()}fs.writeFileSync(path.join(dir,'target.json'),JSON.stringify({engine,version,fingerprint,expectedProfiles,selectedLocales:locales,selectedWidths:widths,results},null,2));if(results.length!==expectedProfiles||results.some(r=>r.errors.length||!r.selectorPass||!r.product_ctasPass||!r.market_product_contextPass||!r.language_query_submitPass||!r.privacyPass||r.cta.length!==4||r.cta.some(a=>!a.pass)||!r.submission?.databasePass))process.exitCode=1;})().catch(e=>{console.error(e);process.exit(1)});
