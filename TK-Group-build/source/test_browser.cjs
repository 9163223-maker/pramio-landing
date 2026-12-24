const {chromium}=require('playwright');
(async()=>{let b=await chromium.launch({executablePath:'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
const errors=[],results=[];let count=0;
for(const lang of ['en','ru','fa','hi','id','vi','ar'])for(const width of [390,1440]){
 const context=await b.newContext({viewport:{width,height:width===390?844:900}});
 for(const path of ['','products/','products/wheat-3/','logistics/','rfq/','suppliers/','markets/india/']){
  const page=await context.newPage();page.on('pageerror',e=>errors.push({lang,path,error:e.message}));await page.route('**/content.php?*',r=>r.fulfill({status:200,contentType:'application/json',body:'{"ok":true,"content":{}}'}));
  const response=await page.goto('http://127.0.0.1:8765/TK-Group/'+lang+'/'+path,{waitUntil:'domcontentloaded'});
  await page.evaluate(()=>document.fonts.ready);const data=await page.evaluate(()=>({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,broken:[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src),dir:document.documentElement.dir,h1:document.querySelector('h1')?.textContent,inputs:document.querySelectorAll('form input').length}));
  if(response.status()!==200||data.scroll>data.width+1||data.broken.length||!data.h1||(lang==='ar'||lang==='fa')&&data.dir!=='rtl')errors.push({lang,path,width,data,http:response.status()});count++;
  if(width===390&&lang==='en'&&path===''){await page.locator('.mobile-toggle').click();if(!await page.locator('.nav').isVisible())errors.push('mobile menu failed');await page.locator('.mobile-toggle').click();await page.screenshot({path:'work/home-mobile.png',fullPage:false});}
  if(width===1440&&lang==='en'&&path==='')await page.screenshot({path:'work/home-desktop.png',fullPage:false});
  if(width===390&&lang==='ar'&&path==='')await page.screenshot({path:'work/home-rtl.png',fullPage:false});
  if(path==='logistics/'){await page.locator('[data-route="mundra"]').click();if(!(await page.locator('.mapdetail').textContent()).trim())errors.push('map click failed');}
  if(path==='products/'){await page.locator('#product-search').fill('zzzzzzzzzzzzz');if(!await page.locator('#no-results').isVisible())errors.push('search failed');}
  if(path==='rfq/'){await page.goto('http://127.0.0.1:8765/TK-Group/'+lang+'/rfq/?product=wheat-3');if(await page.locator('[name=product]').inputValue()!=='wheat-3')errors.push('prefill failed');}
  await page.close();
 }
 await context.close();
}
await b.close();console.log(JSON.stringify({pages:count,errors},null,2));process.exitCode=errors.length?1:0;})().catch(e=>{console.error(e);process.exit(1)})
