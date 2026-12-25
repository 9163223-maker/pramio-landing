// Live disposable PHP entry-point localization integration (no production).
const assert=require('node:assert/strict');
const {chromium,webkit}=require(process.env.TK_PLAYWRIGHT_MODULE||'playwright');
const local=process.env.TK_LOCALE_LOCAL||'http://127.0.0.1:8773/TK-Group/';
const trusted=process.env.TK_LOCALE_TRUSTED||'http://127.0.0.1:8774/TK-Group/';
const engine=process.env.TK_LOCALE_ENGINE||'chromium';
for(const base of [local,trusted])if(!/^http:\/\/(127\.0\.0\.1|localhost):\d+\/TK-Group\/$/.test(base))throw Error('Disposable local test URL required');
if(!['chromium','webkit'].includes(engine))throw Error('Invalid requested engine');
const run=async()=>{
 const options={headless:true,...(engine==='chromium'?{...(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{}),args:['--no-sandbox','--disable-dev-shm-usage']}: {})};
 const browser=await (engine==='chromium'?chromium:webkit).launch(options);
 let checks=0;
 const pass=(condition,name)=>{assert.ok(condition,name);checks++};
 const watch=p=>{let calls=0;p.on('request',r=>{if(new URL(r.url()).pathname.endsWith('/locale.php'))calls++});return ()=>calls};
 const gotoLocale=async(p,base,path='')=>{await p.goto(base+path);};
 const pathIs=async(p,path)=>p.waitForURL(u=>u.pathname==='/TK-Group/'+path,{timeout:5000});
 const menu=async(p,lang)=>{await p.locator('details.lang summary').click();await p.locator('a[data-lang="'+lang+'"]').click()};
 try{
  const c=await browser.newContext({locale:'en-US',viewport:{width:1600,height:900}});
  const p=await c.newPage();const calls=watch(p);
  await gotoLocale(p,trusted,'?product=wheat-3&market=india&source=%2Fqa&locale=ru#main');
  await pathIs(p,'fa/');let u=new URL(p.url());
  pass(u.searchParams.get('product')==='wheat-3'&&u.searchParams.get('market')==='india'&&u.searchParams.get('source')==='/qa'&&!u.searchParams.has('locale')&&u.hash==='#main','trusted country wins, context/hash preserved');
  pass(calls()===1&&await p.evaluate(()=>localStorage.getItem('tkgroup_lang'))===null,'one country lookup, auto choice not stored');
  await menu(p,'ru');await pathIs(p,'ru/');u=new URL(p.url());
  pass(u.searchParams.get('product')==='wheat-3'&&u.hash==='#main'&&await p.evaluate(()=>localStorage.getItem('tkgroup_lang'))==='ru','manual language sets persistent preference + preserves context');
  const before=calls();await gotoLocale(p,trusted,'?market=iran#main');await pathIs(p,'ru/');
  pass(calls()===before&&new URL(p.url()).searchParams.get('market')==='iran','explicit preference bypasses country lookup');
  await gotoLocale(p,trusted,'en/rfq/?product=wheat-3&market=india&source=%2Fqa#main');await pathIs(p,'en/rfq/');
  pass(calls()===before&&await p.locator('[name=product]').inputValue()==='wheat-3','explicit language URL unchanged and RFQ preserved');
  await menu(p,'vi');await pathIs(p,'vi/rfq/');u=new URL(p.url());
  pass(u.searchParams.get('market')==='india'&&u.searchParams.get('source')==='/qa'&&u.hash==='#main'&&await p.locator('[name=product]').inputValue()==='wheat-3'&&await p.locator('[name=market_context]').inputValue()==='india'&&await p.locator('[name=country]').inputValue()===''&&await p.locator('[name=destination]').inputValue()===''&&await p.locator('[data-rfq-market-context]').isVisible(),'manual RFQ language switch keeps product market/source and hash');
  await c.close();
  for(const [locale,expected] of [['mr-IN','ru'],['de-DE','ru'],['ru-RU','ru'],['kk-KZ','ru'],['uz-UZ','ru']]){
   const cx=await browser.newContext({locale});const page=await cx.newPage();const requests=watch(page);
   await gotoLocale(page,local);await pathIs(page,expected+'/');
   pass(requests()===(locale==='ru-RU'?0:1)&&await page.evaluate(()=>localStorage.getItem('tkgroup_lang'))===null,'browser fallback '+locale+' -> '+expected);
   await cx.close();
  }
  // Foreign VPN exit: trusted country IR, Russian language still wins.
  const vpn=await browser.newContext({locale:'ru-RU',viewport:{width:390,height:844}});const vp=await vpn.newPage();const vc=watch(vp);
  await gotoLocale(vp,trusted,'?source=vpn#main');await pathIs(vp,'ru/');
  pass(vc()===0&&new URL(vp.url()).searchParams.get('source')==='vpn','Russian primary browser language wins foreign VPN country');
  await menu(vp,'en');await pathIs(vp,'en/');await gotoLocale(vp,trusted);await pathIs(vp,'en/');
  pass(vc()===0&&await vp.evaluate(()=>localStorage.getItem('tkgroup_lang'))==='en','explicit English choice wins Russian browser and VPN country');await vpn.close();
  const bot=await browser.newContext({userAgent:'Googlebot/2.1'});const bp=await bot.newPage();const bc=watch(bp);
  await gotoLocale(bp,trusted);await bp.waitForTimeout(1300);
  pass(new URL(bp.url()).pathname==='/TK-Group/'&&bc()===0,'crawler remains on canonical root without country lookup');
  await bot.close();
  const fail=await browser.newContext({locale:'vi-VN'});const fp=await fail.newPage();
  await fp.route('**/locale.php',route=>route.fulfill({status:200,contentType:'application/json',body:'{"country":"RU","locale":"https://evil.invalid/","source":"server"}'}));
  await gotoLocale(fp,trusted,'?source=%2Fqa#main');await pathIs(fp,'ru/');
  pass(new URL(fp.url()).origin===new URL(trusted).origin&&new URL(fp.url()).hash==='#main','invalid locale response falls back to Russian, never external redirect');
  await fail.close();
  const race=await browser.newContext({locale:'en-US',viewport:{width:1600,height:900}});const rp=await race.newPage();
  await rp.route('**/locale.php',async route=>{await new Promise(r=>setTimeout(r,800));try{await route.fulfill({status:200,contentType:'application/json',body:'{"country":"IR","locale":"fa","source":"server"}'})}catch{}});
  await gotoLocale(rp,trusted);await menu(rp,'id');await pathIs(rp,'id/');await rp.waitForTimeout(1100);
  pass(new URL(rp.url()).pathname==='/TK-Group/id/'&&await rp.evaluate(()=>localStorage.getItem('tkgroup_lang'))==='id','manual immediate choice wins in-flight country response');
  await race.close();
  console.log(engine+' locale live-browser PASS '+checks+' scenario assertions');
 }finally{await browser.close()}
};
run().catch(e=>{console.error(e);process.exit(1)});
