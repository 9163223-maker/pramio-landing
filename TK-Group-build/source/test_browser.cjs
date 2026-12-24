const {chromium,webkit}=require('playwright');
const engine=process.env.TK_QA_ENGINE||'chromium';
const fs=require('fs');fs.mkdirSync('qa',{recursive:true});
const catalog=JSON.parse(fs.readFileSync('TK-Group/assets/catalog.json','utf8'));
const langs=process.env.TK_QA_LANG?[process.env.TK_QA_LANG]:catalog.languages;
const base='http://127.0.0.1:8765/TK-Group/';
const widths=engine==='webkit'?[320,375,390,430,768,1440]:[320,390,768,1024,1440,2560];
(async()=>{const browser=await (engine==='webkit'?webkit:chromium).launch(engine==='webkit'?{headless:true}:{...(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{}),headless:true,args:['--no-sandbox']});
const errors=[];let count=0,controls=0;
const check=(ok,detail)=>{if(!ok)errors.push(detail)};
for(const lang of langs) for(const width of widths){
 const context=await browser.newContext({viewport:{width,height:width<=390?844:900},reducedMotion:'reduce',...(engine==='webkit'&&width<=430?{isMobile:true,hasTouch:true,deviceScaleFactor:2}: {})});
 const page=await context.newPage();let current='';
 page.on('pageerror',e=>errors.push({lang,width,path:current,js:e.message}));
 page.on('response',r=>{if(r.status()>=400&&r.url().startsWith(base)&&!r.url().includes('content.php'))errors.push({lang,width,path:current,http:r.status(),url:r.url()})});
 for(const route of catalog.pages){
  current=route;
  const label={lang,width,path:route};const url=base+lang+'/'+(route?route+'/':'');
  try{
   const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:20000});
   await page.evaluate(async()=>{await document.fonts.ready;await Promise.allSettled([...document.images].map(i=>{i.loading='eager';return i.decode()}))});
   const data=await page.evaluate(()=>({width:document.documentElement.clientWidth,scroll:Math.max(document.documentElement.scrollWidth,document.body.scrollWidth),broken:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),dir:document.documentElement.dir,lang:document.documentElement.lang,h1:document.querySelectorAll('h1').length,ids:[...document.querySelectorAll('[id]')].map(e=>e.id),navFit:[...document.querySelectorAll('.header .nav a')].every(a=>{const r=a.getBoundingClientRect();return !r.width||(a.scrollWidth<=a.clientWidth+1&&r.left>=0&&r.right<=document.documentElement.clientWidth+1&&(document.documentElement.clientWidth<=1200||getComputedStyle(a).overflowWrap==='normal'))}),langWidth:document.querySelector('.lang summary').getBoundingClientRect().width,over:[...document.querySelectorAll('main *,header *,footer *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>document.documentElement.clientWidth+1||r.left< -1)&&!e.closest('.honey')&&!e.closest('svg')}).slice(0,8).map(e=>e.className?.baseVal??e.className)}));
   check(response?.status()===200&&data.scroll<=data.width+1&&!data.broken.length&&data.h1===1&&data.navFit&&data.langWidth>=48&&data.lang===lang&&data.dir===(['ar','fa'].includes(lang)?'rtl':'ltr')&&new Set(data.ids).size===data.ids.length,{...label,data,http:response?.status()});
   // Assert actual text ranges, not only page width; WebKit renders iOS-like controls.
   const wordDefects=await page.evaluate(()=>{
     const bad=[];const nodes=document.querySelectorAll('h1,h2,h3,.button,.header .nav a,.cardlink');
     for(const el of nodes){
       if(!el.getBoundingClientRect().width)continue;
       const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
       while(walker.nextNode()){
        const node=walker.currentNode;
        for(const m of node.textContent.matchAll(/[\p{L}\p{M}]{5,}/gu)){
         const r=document.createRange();r.setStart(node,m.index);r.setEnd(node,m.index+m[0].length);
         const boxes=[...r.getClientRects()].filter(b=>b.width>0);
         if(!boxes.length)continue;
         const ys=boxes.map(b=>b.top), bounds=el.getBoundingClientRect();
         if(Math.max(...ys)-Math.min(...ys)>5||boxes.some(b=>b.left<bounds.left-2||b.right>bounds.right+2||b.left< -2||b.right>innerWidth+2))bad.push({word:m[0],element:el.tagName,text:el.textContent.slice(0,100)});
        }
       }
     }
     return bad.slice(0,12);
   });
   check(!wordDefects.length,{...label,wordDefects});
   const arrowText=await page.locator('.button,.cardlink,.mobile-toggle,.lang summary').allTextContents();
   check(!arrowText.some(t=>/[↗↖☰◎▾]/u.test(t)),{...label,arrowText});
   // Explicit actions at representative mobile/desktop widths; every route gets full render checks.
   if(width===390||width===1440){
    if(route===''&&width===390){const toggle=page.locator('.mobile-toggle');await toggle.click();check(await page.locator('.nav').isVisible()&&await toggle.getAttribute('aria-expanded')==='true',{...label,menu:'open'});await page.keyboard.press('Escape');check(!await page.locator('.nav').isVisible()&&await toggle.getAttribute('aria-expanded')==='false',{...label,menu:'close'});controls+=2}
    if(['','logistics','presence','markets'].includes(route)){
     const buttons=page.locator('[data-route]');for(const id of ['mundra','astara','jakarta']){
      const btn=page.locator('[data-route="'+id+'"]');await btn.click();const detail=await btn.getAttribute('data-detail');
      check(await btn.getAttribute('aria-pressed')==='true'&&await page.locator('[data-route][aria-pressed=true]').count()===1&&await page.locator('.route.active').count()===1&&await page.locator('.route.active').getAttribute('data-target')===id&&await page.locator('.mapdetail').textContent()===detail,{...label,map:id});
      controls++;
     }
     const dot=page.locator('[data-map-route="mundra"]');await dot.focus();await page.keyboard.press('Enter');check(await page.locator('.route.active').getAttribute('data-target')==='mundra',{...label,map:'keyboard'});controls++;
    }
    if(route==='products'){
     await page.locator('#product-search').fill('zzzzzzzzzzzz');check(await page.locator('#no-results').isVisible()&&await page.locator('[data-product-card]:visible').count()===0,{...label,search:'empty'});
     await page.locator('#product-search').fill('');check(await page.locator('[data-product-card]:visible').count()===17&&!await page.locator('#no-results').isVisible(),{...label,search:'reset'});controls+=2;
    }
    if(route==='rfq'){
     await page.goto(url+'?product=wheat-3&market=India');check(await page.locator('[name=product]').inputValue()==='wheat-3'&&await page.locator('[name=country]').inputValue()==='India',{...label,prefill:'failed'});controls++;
     const transport=page.locator('[name=transport]'),inc=page.locator('[name=incoterms]');await transport.selectOption('ship');await inc.selectOption('CIF');await transport.selectOption('hopper');check(await inc.inputValue()===''&&await inc.locator('option[value=CIF]').isDisabled(),{...label,incoterms:'rail'});controls++;
    }
    if(route==='suppliers'){check(await page.locator('[name=country]').count()===1&&await page.locator('[name=location]').count()===1,{...label,supplier:'duplicate'});controls++}
    if(['','products/wheat-3','logistics','suppliers'].includes(route)){if(route==='logistics'){await page.locator('.mapbox').scrollIntoViewIfNeeded();await page.screenshot({path:'qa/'+lang+'-'+width+'-map.png',fullPage:false});}await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:'qa/'+lang+'-'+width+'-'+(route||'home').replaceAll('/','-')+'.png',fullPage:false});}
   }
  }catch(e){errors.push({...label,error:String(e)});}
  count++;
 }
 await context.close();
}
await browser.close();console.log(JSON.stringify({engine,languages:langs,widths,pages:count,controls,errors},null,2));process.exitCode=errors.length?1:0;})().catch(e=>{console.error(e);process.exit(1)})
