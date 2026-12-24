// Release matrix: each (engine, locale, route, viewport) is a real navigation.
// Never convert a launch/network/timeout failure to a pass. Keep partial results
// and screenshots for diagnosis; no local mocks of PHP, content or form delivery.
const {chromium,webkit}=require('playwright');
const fs=require('fs');
const crypto=require('crypto');
const path=require('path');
const engine=process.env.TK_QA_ENGINE||'chromium';
if(!['chromium','webkit'].includes(engine))throw Error('Unsupported engine '+engine);
const base=process.env.TK_QA_BASE||'http://127.0.0.1:8765/TK-Group/';
if(!/^http:\/\/(127\.0\.0\.1|localhost):\d+\/TK-Group\/$/.test(base))throw Error('QA only runs against a disposable local server');
const manifestBytes=fs.readFileSync('TK-Group/ops/manifest.json');
const packageManifestSha256=crypto.createHash('sha256').update(manifestBytes).digest('hex');
const packageRelease=JSON.parse(manifestBytes).release;
const catalog=JSON.parse(fs.readFileSync('TK-Group/assets/catalog.json','utf8'));
const allWidths=[320,360,390,428,768,1024,1440,1920,2560];
const langs=process.env.TK_QA_LANG?process.env.TK_QA_LANG.split(','):catalog.languages;
const widths=process.env.TK_QA_WIDTHS?process.env.TK_QA_WIDTHS.split(',').map(Number):allWidths;
const routes=process.env.TK_QA_ROUTES?process.env.TK_QA_ROUTES.split(',').map(x=>x==='home'?'':x):catalog.pages;
const baseline=process.env.TK_QA_RELEASE==='R004'; // explicit retrospective run; production CI must never set this
const workers=Number(process.env.TK_QA_WORKERS||2);
if(!Number.isInteger(workers)||workers<1||workers>8||langs.some(l=>!catalog.languages.includes(l))||widths.some(x=>!allWidths.includes(x)&&!(process.env.TK_QA_ADHOC==='1'&&Number.isInteger(x)&&x>=200&&x<=4000))||routes.some(x=>!catalog.pages.includes(x)))throw Error('Invalid QA shard selector');
if(new Set(langs).size!==langs.length||new Set(widths).size!==widths.length||new Set(routes).size!==routes.length)throw Error('Duplicate QA shard');
const fullSelection=langs.length===7&&widths.length===9&&routes.length===60;
let failureScreenshots=0;
const qaDir=process.env.TK_QA_DIR||'qa';
fs.mkdirSync(qaDir,{recursive:true});

const errors=[];const limitations=[];const rendered=[];const interactions=[];const extra=[];
const marker=(label,id,ok,detail={})=>{if(!ok)errors.push({...detail,...label,id});return ok};
const slug=x=>x.replaceAll('/','-')||'home';
const micros=lang=>({ru:['Железнодорожные','Сельскохозяйственная']})[lang]||[];
const screenshotRoutes=new Set(['','products','products/wheat-3','logistics','logistics/hopper','suppliers','rfq','markets','presence']);
const screenWidths=new Set([320,390,768,1024,1440,2560]);
const focusSelector='a,button,summary,input,select,textarea,[role="button"]';
function report(){
 const passed=rendered.filter(x=>x.pass).length;
 const controlsPassed=interactions.filter(x=>x.pass).length;
 const extraPassed=extra.filter(x=>x.pass).length;
 const fail=rendered.length-passed,notRun=langs.length*widths.length*routes.length-rendered.length;
 return {engine,browserVersion,packageManifestSha256,release:baseline?'R004-baseline':packageRelease,selected:{languages:langs,widths,routes:routes.length},fullSelection,expectedPages:langs.length*widths.length*routes.length,pages:{attempted:rendered.length,pass:passed,fail,notRun},controls:{attempted:interactions.length,pass:controlsPassed,fail:interactions.length-controlsPassed},extra:{attempted:extra.length,pass:extraPassed,fail:extra.length-extraPassed},errors,limitations,failureScreenshots,results:{pages:rendered,controls:interactions,extra},physicalIPhone:'BLOCKED: simulated WebKit, not a physical iPhone'};
}
let browserVersion=null;
function checkpoint(){const f=path.join(qaDir,'matrix.partial.json');fs.writeFileSync(f+'.tmp',JSON.stringify(report()));fs.renameSync(f+'.tmp',f);}
async function inspect(page,{lang,width,route,mode}){
 return page.evaluate(({lang,width,mode,baseline})=>{
   // Layout readback only. Force decode lazy resources to verify every image even
   // below the fold; we separately inspect original loading attributes statically.
   const fault=[];
   const warn=[];
   const sl=(e)=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?' .'+e.className.trim().split(/\s+/).slice(0,2).join('.'): '');
   const rect=e=>e.getBoundingClientRect();
   const visible=e=>{if(!e||e.closest('[hidden],.honey,.skip')||!e.isConnected)return false;const r=rect(e),s=getComputedStyle(e);return r.width>.5&&r.height>.5&&s.visibility!=='hidden'&&s.display!=='none'&&s.opacity!=='0'};
   const vw=document.documentElement.clientWidth;
   const client=(e)=>({x:e.getBoundingClientRect().left+e.clientLeft,w:e.clientWidth});
   const err=(id,detail)=>{if(fault.length<80)fault.push({id,...detail})};
   const doc=document.documentElement,body=document.body;
   const rootW=Math.max(doc.scrollWidth,body.scrollWidth);
   if(rootW>vw+1)err('horizontal-overflow',{rootW,vw});
   if(['hidden','clip'].includes(getComputedStyle(body).overflowX)||['hidden','clip'].includes(getComputedStyle(doc).overflowX))err('global-overflow-mask',{body:getComputedStyle(body).overflowX,root:getComputedStyle(doc).overflowX});
   if(![width,width-1,width-2].includes(vw))err('incorrect-mobile-viewport',{vw,configured:width}); // catches iOS visual viewport runaway
   if(doc.lang!==lang||doc.dir!==(['fa','ar'].includes(lang)?'rtl':'ltr'))err('lang-dir',{actual:[doc.lang,doc.dir]});
   if(document.querySelectorAll('main h1').length!==1)err('h1',{count:document.querySelectorAll('main h1').length});
   const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
   if(new Set(ids).size!==ids.length)err('duplicate-id',{ids:ids.filter((e,i)=>ids.indexOf(e)!==i).slice(0,5)});
   // Inspect all visible layout boxes. Content clipped by cards or accidental
   // overflow is not silently skipped. An intentionally cropped image inside a
   // media region is handled separately (image cover is a design choice).
   for(const e of document.querySelectorAll('main *,header *,footer *')){
     if(!visible(e)||e.closest('svg')||e.tagName==='IMG')continue;
     const r=rect(e);
     if(r.left< -2||r.right>vw+2)err('element-outside-viewport',{el:sl(e),left:Math.round(r.left),right:Math.round(r.right),vw});
   }
   const critical='h1,h2,h3,h4,.button,.cardlink,.card p,.card-index,.pagehead p,.hero p,.nav a,.pill,.maplinks button,.mapdetail,.specrow,footer h3,footer li a,label,.status-msg';
   const seen=new Set();
   for(const el of document.querySelectorAll(critical)){
     if(!visible(el))continue;
     const bounds=rect(el),walk=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);
     while(walk.nextNode()){
       const node=walk.currentNode;
       if(seen.has(node)||!visible(node.parentElement))continue;
       seen.add(node);
       // Contiguous Unicode letter/mark words (including Arabic/Persian joiners
       // and Devanagari marks). Explicit hyphens and whitespace are legitimately
       // breakable. Range rectangles differentiate actual shaping/line breaks
       // from CSS rules. Bidirectional fragments on the SAME line are accepted.
       for(const word of node.textContent.matchAll(/[\p{L}\p{M}\u200c\u200d]{2,}/gu)){
        const range=document.createRange();range.setStart(node,word.index);range.setEnd(node,word.index+word[0].length);
        const boxes=[...range.getClientRects()].filter(r=>r.width>.4&&r.height>.4);
        if(!boxes.length)continue;
        const ys=boxes.map(r=>(r.top+r.bottom)/2), heights=boxes.map(r=>r.height);
        const lineDiff=Math.max(...ys)-Math.min(...ys);const tol=Math.max(5,Math.min(...heights)*.65);
        if(lineDiff>tol)err('word-split',{word:word[0],el:sl(el),text:el.textContent.trim().slice(0,130),lines:boxes.map(r=>Math.round(r.top))});
        if(boxes.some(r=>r.left<bounds.left-3||r.right>bounds.right+3||r.left< -2||r.right>vw+2))err('word-clipped',{word:word[0],el:sl(el),text:el.textContent.trim().slice(0,130)});
        // Ancestor clipping hidden/clip: do not confuse a deliberate scrolling
        // menu with text falling outside a clipping card.
        let ancestor=node.parentElement;
        while(ancestor&&ancestor!==doc&&ancestor!==body){
          const st=getComputedStyle(ancestor);
          if(['hidden','clip'].includes(st.overflowX)||['hidden','clip'].includes(st.overflowY)){
            const clip=rect(ancestor),x=clip.left+ancestor.clientLeft,y=clip.top+ancestor.clientTop;
            const bad=boxes.some(r=>(['hidden','clip'].includes(st.overflowX)&&(r.left<x-3||r.right>x+ancestor.clientWidth+3))||(['hidden','clip'].includes(st.overflowY)&&(r.top<y-3||r.bottom>y+ancestor.clientHeight+3)));
            if(bad)err('ancestor-text-clipping',{word:word[0],el:sl(el),clip:sl(ancestor)});
          }
          ancestor=ancestor.parentElement;
        }
       }
     }
   }
   const header=document.querySelector('.header');
   const overlap=(a,b)=>{let x=rect(a),y=rect(b);return Math.min(x.right,y.right)-Math.max(x.left,y.left)>2&&Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>2};
   if(!header)err('missing-header',{});
   else{
     if(!baseline&&width>=1360&&!visible(header.querySelector('.nav')))err('desktop-menu-hidden',{});
     if(!baseline&&width<=1359&&!visible(header.querySelector('.mobile-toggle')))err('mobile-drawer-toggle-hidden',{});
     const parts=[...header.querySelectorAll('.brand,.nav,.actions')].filter(visible);
     for(let i=0;i<parts.length;i++)for(let j=i+1;j<parts.length;j++)if(overlap(parts[i],parts[j]))err('header-overlap',{a:sl(parts[i]),b:sl(parts[j])});
     for(const navLink of header.querySelectorAll('.nav a'))if(visible(navLink)&&navLink.scrollWidth>navLink.clientWidth+2)err('nav-text-overflow',{text:navLink.innerText});
     if(!baseline){const chevron=header.querySelector('.lang summary .chevron');if(!chevron||!visible(chevron))err('language-chevron-missing',{});else{
       const style=getComputedStyle(chevron), matrix=new DOMMatrixReadOnly(style.transform==='none'?'matrix(1,0,0,1,0,0)':style.transform);
       if(parseFloat(style.borderRightWidth)<1||parseFloat(style.borderBottomWidth)<1||parseFloat(style.borderLeftWidth)>.5||parseFloat(style.borderTopWidth)>.5||matrix.a<.6||matrix.b<.6||matrix.c>-.6||matrix.d<.6)
        err('language-chevron-direction',{dir:doc.dir,borders:[style.borderTopWidth,style.borderRightWidth,style.borderBottomWidth,style.borderLeftWidth],matrix:style.transform});
     }}
     const logo=header.querySelector('.brand img'), footLogo=document.querySelector('footer .brand img');
     if(!baseline){
       if(!logo||!footLogo)err('brand-svg-missing',{});
       else{
         if(!/brand-light\.svg(?:\?|$)/.test(logo.currentSrc||logo.src)||!/brand-dark\.svg(?:\?|$)/.test(footLogo.currentSrc||footLogo.src))err('brand-svg-source',{header:logo.currentSrc,footer:footLogo.currentSrc});
         if(!logo.naturalWidth||!footLogo.naturalWidth||!logo.alt.trim()||!footLogo.alt.trim())err('brand-svg-invalid',{});
         const r=rect(logo);if(r.width<88||r.height<18||r.width>400||r.height>90)err('brand-size',{actualWidth:r.width,actualHeight:r.height});
         if(logo.naturalWidth&&Math.abs(r.width/r.height-logo.naturalWidth/logo.naturalHeight)>.15*(logo.naturalWidth/logo.naturalHeight))err('brand-stretch',{natural:[logo.naturalWidth,logo.naturalHeight],shown:[r.width,r.height]});
       }
     }
   }
   if(!baseline){
     for(const grid of document.querySelectorAll('.grid')){
       const rows=[];
       for(const media of grid.querySelectorAll(':scope > .card .media')){
         if(!visible(media))continue;const r=rect(media),ratio=r.width/r.height;
         if(Math.abs(ratio-1.6)>.035)err('card-media-aspect',{el:sl(media),actual:[r.width,r.height],ratio});
         const im=media.querySelector('img');if(!im||!visible(im)||Math.abs(rect(im).height-r.height)>1.5||Math.abs(rect(im).width-r.width)>1.5||getComputedStyle(im).objectFit!=='cover')err('card-media-fill',{el:sl(media),source:im?.getAttribute('src')});
         let row=rows.find(x=>Math.abs(x.top-r.top)<3);if(!row){row={top:r.top,hs:[]};rows.push(row)}row.hs.push(r.height);
       }
       for(const row of rows)if(row.hs.length>1&&Math.max(...row.hs)-Math.min(...row.hs)>2)err('card-media-row-unequal',{heights:row.hs.map(v=>+v.toFixed(1))});
     }
     for(const map of document.querySelectorAll('.mapbox svg')){
       const b=map.viewBox.baseVal;
       for(const label of map.querySelectorAll('text')){const r=label.getBBox();if(r.x<b.x-.5||r.y<b.y-.5||r.x+r.width>b.x+b.width+.5||r.y+r.height>b.y+b.height+.5)err('map-label-clipped',{text:label.textContent,svgX:r.x,svgRight:r.x+r.width,svgY:r.y,svgBottom:r.y+r.height});}
     }
   }
   // Actual image load, assigned accessible name and nonzero aspect, excluding
   // SVG purely decorative elements only when deliberately hidden from a11y.
   for(const im of document.images){if(!im.naturalWidth)err('broken-image',{src:im.currentSrc||im.src});if(!im.getAttribute('alt')?.trim()&&!im.closest('[aria-hidden=true]'))err('image-no-alt',{src:im.getAttribute('src')});if(visible(im)&&rect(im).height<1)err('image-collapsed',{src:im.src});}
   const ui=/[\u2190-\u21ff\u23e9-\u23fa\u25a0-\u25ff\u2600-\u26ff\u2700-\u27bf\u2900-\u297f\u2b00-\u2bff\u{1f000}-\u{1faff}\ufe0f\u20e3]/u;
   for(const el of document.querySelectorAll('button,a,summary,[role=button],.cardlink,.status-msg')){
     if(!visible(el))continue;
     // Only interface chrome text; commercial prose and national script allowed.
     const own=[...el.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('');
     const text=[own,el.getAttribute('aria-label')||'',el.getAttribute('title')||''];
     for(const pseudo of ['::before','::after'])text.push(getComputedStyle(el,pseudo).content||'');
     if(text.some(t=>ui.test(t)))err('decorative-unicode',{el:sl(el),text:text.join(' ').slice(0,120)});
     if(el.matches('button,summary')&&!el.textContent.trim()&&!el.getAttribute('aria-label')&&!el.getAttribute('title'))err('unlabelled-control',{el:sl(el)});
     if(el.matches('.button,.mobile-toggle,.lang summary,form button[type=submit]')&&!el.closest('.nav')){
       let r=rect(el);if(r.height<43.5||r.width<43.5)err('primary-target-too-small',{el:sl(el),text:el.innerText.trim().slice(0,80),h:r.height,w:r.width});
     }
   }
   for(const el of document.querySelectorAll('form input:not([type=hidden],[type=checkbox]),form select,form textarea')){
     if(!visible(el))continue;
     if(!el.labels?.length&&!el.getAttribute('aria-label'))err('form-control-without-label',{name:el.name});
     if(rect(el).height<39.5)err('field-too-short',{name:el.name,h:rect(el).height});
   }
   // Contrast on known solid backgrounds only; gradients/images need screenshot
   // inspection, never treated as automated contrast PASS.
   function rgba(v){const m=v.match(/^rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,\s/]+([\d.]+))?\s*\)$/);return m?[+m[1],+m[2],+m[3],m[4]===undefined?1:+m[4]]:null}
   function blend(f,b){const a=f[3]+b[3]*(1-f[3]);return a?[(f[0]*f[3]+b[0]*b[3]*(1-f[3]))/a,(f[1]*f[3]+b[1]*b[3]*(1-f[3]))/a,(f[2]*f[3]+b[2]*b[3]*(1-f[3]))/a,a]:[0,0,0,0]}
   function lum(c){return [0,1,2].map(i=>c[i]/255).map(v=>v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4)).reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0)}
   function back(e){let b=[0,0,0,0];for(let a=e;a&&a.nodeType===1;a=a.parentElement){const s=getComputedStyle(a);if(s.backgroundImage!=='none')return null;const c=rgba(s.backgroundColor);if(c)b=blend(b,c);if(b[3]>.995)return b}return blend(b,[255,255,255,1])}
   let contrastMeasured=0,contrastManual=0;
   const contrastSeen=new Set();
   for(const e of document.querySelectorAll('h1,h2,h3,h4,.button,.cardlink,.card p,.nav a,.pill,.maplinks button,footer a,.mapdetail,.muted,label')){
     if(!visible(e)||!e.textContent.trim()||contrastSeen.has(e))continue;
     contrastSeen.add(e);
     const s=getComputedStyle(e),f=rgba(s.color),bg=back(e);
     // Hero photographic composite, pseudo-overlay and image-backed regions are
     // deliberately visual-only. Do not claim contrast result from an opaque fallback.
     if(!f||!bg||e.closest('.hero')||e.closest('[style*="background-image"]')){contrastManual++;continue}
     const c=blend(f,bg),l1=lum(c),l2=lum(bg),ratio=(Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05);
     const px=parseFloat(s.fontSize),wt=parseInt(s.fontWeight,10);const min=px>=24||(px>=18.66&&wt>=700)?3:4.5;
     contrastMeasured++;
     if(ratio+0.04<min)err('solid-background-contrast',{el:sl(e),text:e.textContent.trim().slice(0,80),ratio:+ratio.toFixed(2),min});
   }
   return {fault,warn,metrics:{viewport:vw,scroll:rootW,images:document.images.length,contrastMeasured,contrastManual,fonts:document.fonts.status}};
 },{lang,width,mode,baseline});
}
async function settle(page){
 await page.evaluate(async()=>{
   await document.fonts.ready;
   const ims=[...document.images];
   await Promise.allSettled(ims.map(i=>{i.loading='eager';return i.decode()}));
   await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 });
}
async function goto(page,url,label){
 const contentPromise=page.waitForResponse(r=>r.url().includes('/TK-Group/content.php?'),{timeout:12000}).catch(()=>null);
 const response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:25000});
 const content=await contentPromise;
 let ok=false;
 try{ if(content?.ok()){const json=await content.json();ok=json.ok===true;} }catch{}
 marker(label,'dynamic-content',ok,{status:content?.status()??null});
 await settle(page);
 return response?.status()===200;
}
async function ctrl(label,id,fn){
 let pass=false;try{pass=!!(await fn())}catch(e){marker(label,id,false,{error:String(e)})}
 if(!pass&&!errors.some(e=>e.id===id&&e.lang===label.lang&&e.width===label.width&&e.route===label.route))marker(label,id,false);
 interactions.push({...label,id,pass});return pass;
}
async function controls(page,label,url){
 const {route,width,lang}=label;
 if(route===''&&width<=428){
  const toggle=page.locator('.mobile-toggle');
  await ctrl(label,'menu-open',async()=>{await toggle.click();return await page.locator('.nav').isVisible()&&await toggle.getAttribute('aria-expanded')==='true'});
  await ctrl(label,'menu-visible-actions',async()=>{let a=await page.locator('.nav a').first().boundingBox(),b=await page.locator('.nav a').last().boundingBox();return !!(a&&b&&a.height>=24&&b.height>=24&&a.x>=0&&b.x>=0)});
  if([320,390].includes(width))await page.screenshot({path:path.join(qaDir,[engine,lang,width,'mobile-menu-open'].join('-')+'.png')});
  await ctrl(label,'menu-escape',async()=>{await page.keyboard.press('Escape');return !await page.locator('.nav').isVisible()&&await toggle.getAttribute('aria-expanded')==='false'&&await toggle.evaluate(e=>e===document.activeElement)});
  await ctrl(label,'menu-language-mutual-exclusive',async()=>{await toggle.click();await page.locator('.lang summary').click();return !await page.locator('.nav').isVisible()&&await toggle.getAttribute('aria-expanded')==='false'&&await page.locator('.lang').evaluate(e=>e.open)});
  await ctrl(label,'language-escape',async()=>{await page.keyboard.press('Escape');return !await page.locator('.lang').evaluate(e=>e.open)});
 }
 if(['','logistics','presence','markets'].includes(route)&&[390,1440].includes(width)){
  for(const id of ['mundra','astara','jakarta'])await ctrl(label,'map-endpoint-'+id,async()=>{
   const btn=page.locator('[data-route="'+id+'"]');await btn.click();
   const detail=await btn.getAttribute('data-detail');
   const dot=page.locator('[data-map-route="'+id+'"]');
   const active=(await dot.getAttribute('aria-pressed'))==='true'||await dot.evaluate(e=>e.classList.contains('active'));
   return await btn.getAttribute('aria-pressed')==='true'&&await page.locator('[data-route][aria-pressed=true]').count()===1&&active&&await page.locator('.mapdetail').textContent()===detail&&(!baseline?await page.locator('.mapbox polyline,.mapbox path.route').count()===0:true)
  });
  await ctrl(label,'map-keyboard',async()=>{const d=page.locator('[data-map-route="mundra"]');await d.focus();await page.keyboard.press('Enter');return await page.locator('[data-route="mundra"]').getAttribute('aria-pressed')==='true'});
 }
 if(route==='products'&&[390,1440].includes(width)){
  await ctrl(label,'search-empty',async()=>{await page.locator('#product-search').fill('zzzzzzzzzzzz');return await page.locator('#no-results').isVisible()&&await page.locator('[data-product-card]:visible').count()===0});
  await ctrl(label,'search-reset',async()=>{await page.locator('#product-search').fill('');return await page.locator('[data-product-card]:visible').count()===17&&!await page.locator('#no-results').isVisible()});
  await ctrl(label,'search-real-product',async()=>{const s=await page.locator('[data-product-card] h3').first().textContent();await page.locator('#product-search').fill(s);return await page.locator('[data-product-card]:visible').count()>=1&&await page.locator('[data-product-card]:visible').count()<17&&!await page.locator('#no-results').isVisible()});
 }
 if(route==='rfq'&&[390,1440].includes(width)){
  await ctrl(label,'prefill-product-market',async()=>{await page.goto(url+'?product=wheat-3&market=india&source=products%2Fwheat-3#main',{waitUntil:'domcontentloaded'});return await page.locator('[name=product]').inputValue()==='wheat-3'&&await page.locator('[name=market_context]').inputValue()==='india'&&await page.locator('[name=country]').inputValue()===''&&await page.locator('[name=destination]').inputValue()===''&&await page.locator('[data-rfq-market-context]').isVisible()});
  await ctrl(label,'incoterms-marine-only',async()=>{await page.locator('details[data-rfq-details] summary').click();const t=page.locator('[name=transport]'),i=page.locator('[name=incoterms]');await t.selectOption('ship');await i.selectOption('CIF');await t.selectOption('hopper');return await i.inputValue()===''&&await i.locator('option[value=CIF]').isDisabled()});
  await ctrl(label,'required-form-validation',async()=>{const form=page.locator('form[data-rfq]');return await form.evaluate(e=>!e.checkValidity()&&[...e.querySelectorAll('[required]')].some(f=>!f.validity.valid))});
 }
 if(route==='suppliers'&&[390,1440].includes(width))await ctrl(label,'supplier-location',async()=>await page.locator('[name=country]').count()===1&&await page.locator('[name=location]').count()===1);
 // Cross-language path preservation, actual click and URL (no fake href check).
 if(['products/wheat-3','logistics/hopper','rfq'].includes(route)&&[390,1440].includes(width)){
  await ctrl(label,'language-navigation',async()=>{const target=lang==='en'?'ar':'en';await page.locator('.lang summary').click();const a=page.locator('.lang-list a[data-lang="'+target+'"]');
   const current=new URL(page.url()),expected=new URL(base+target+'/'+route+'/');
   for(const [key,value] of current.searchParams)if(!['lang','locale','language'].includes(key))expected.searchParams.append(key,value);
   expected.hash=current.hash;
   if(new URL(await a.getAttribute('href'),current.href).href!==expected.href)return false;
   await Promise.all([page.waitForURL(expected.href,{timeout:12000}),a.click()]);
   const localeOK=await page.locator('html').getAttribute('lang')===target&&await page.locator('html').getAttribute('dir')===(['ar','fa'].includes(target)?'rtl':'ltr');
   return localeOK&&(route!=='rfq'||(await page.locator('[name=product]').inputValue()==='wheat-3'&&await page.locator('[name=market_context]').inputValue()==='india'&&await page.locator('[name=country]').inputValue()===''&&await page.locator('[name=destination]').inputValue()===''&&await page.locator('[data-rfq-market-context]').isVisible()&&await page.locator('[name=source]').inputValue()==='products/wheat-3'));
  });
 }
}
async function main(){
 const launch=engine==='webkit'?{headless:true}:{...(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{}),headless:true,args:['--no-sandbox','--disable-dev-shm-usage']};
 let browser;
 try{browser=await (engine==='webkit'?webkit:chromium).launch(launch);browserVersion=browser.version()}
 catch(e){limitations.push({id:'engine-unavailable',engine,detail:String(e)});throw e}
 const jobs=langs.flatMap(lang=>widths.map(width=>({lang,width})));
 let cursor=0;
 const auditPage=async(page,label,url,kind)=>{
  const count=()=>errors.filter(e=>e.lang===label.lang&&e.width===label.width&&e.route===label.route&&e.mode===label.mode).length;
  const from=count();
  try{
   const status=await goto(page,url,label);
   marker(label,'navigation-http',status);
   const inspectData=await inspect(page,label);
   for(const fault of inspectData.fault)errors.push({...fault,...label});
   const failBeforeActions=count()>from;
   if(kind==='full'&&(screenWidths.has(label.width)&&screenshotRoutes.has(label.route)||failBeforeActions&&failureScreenshots<100)){
    if(failBeforeActions)failureScreenshots++;
    const name=[engine,label.lang,label.width,slug(label.route),failBeforeActions?'FAIL':'view'].join('-');
    await page.screenshot({path:path.join(qaDir,name+'.png'),fullPage:false});
    if(!failBeforeActions&&label.route==='logistics'&&[390,1440].includes(label.width)){
      await page.locator('.mapbox').scrollIntoViewIfNeeded();await page.screenshot({path:path.join(qaDir,name+'-map.png')});await page.evaluate(()=>window.scrollTo(0,0));
    }
   }
   if(kind==='full')await controls(page,label,url);
   return {pass:count()===from,metrics:inspectData.metrics};
  }catch(e){errors.push({...label,id:'navigation-or-inspection',error:String(e)});return {pass:false};}
 };
 async function worker(){
  while(cursor<jobs.length){
   const {lang,width}=jobs[cursor++];
   const context=await browser.newContext({viewport:{width,height:width<768?844:width>=1920?1080:900},reducedMotion:'reduce',...(width<=428?{isMobile:true,hasTouch:true,deviceScaleFactor:2}:{})});
   const page=await context.newPage();
   let label,events=[];
   page.on('pageerror',e=>events.push({id:'page-js-error',error:e.message}));
   page.on('response',r=>{if(r.status()>=400&&r.url().startsWith(base)&&!r.url().includes('content.php'))events.push({id:'http-resource-error',status:r.status(),url:r.url()})});
   for(const route of routes){
    label={lang,width,route,mode:'portrait'};
    events=[];
    const data=await auditPage(page,label,base+lang+'/'+(route?route+'/':''),'full');
    for(const ev of events)errors.push({...label,...ev});
    rendered.push({...label,...data,pass:data.pass&&!events.length});
    if(rendered.length%25===0)checkpoint();
   }
   await context.close();
  }
 }
 try{await Promise.all(Array.from({length:Math.min(workers,jobs.length)},()=>worker()));
 // Representative landscape + zoom-equivalent CSS viewport. A narrower
 // viewport is an approximation of browser zoom reflow, not native zoom or
 // actual iPhone. These are extra scenarios, excluded from full-matrix count.
 if(!process.env.TK_QA_SKIP_EXTRA&&routes.length===60){
   for(const lang of langs)for(const v of [{width:844,height:390,mode:'landscape-mobile',mobile:true},{width:720,height:900,mode:'200%-desktop-zoom-equivalent',mobile:false}]){
    const context=await browser.newContext({viewport:{width:v.width,height:v.height},...(v.mobile?{isMobile:true,hasTouch:true,deviceScaleFactor:2}:{}),reducedMotion:'reduce'});
    const page=await context.newPage();
    for(const route of ['','products','logistics','rfq']){
     const label={lang,width:v.width,route,mode:v.mode};
     const data=await auditPage(page,label,base+lang+'/'+(route?route+'/':''),'extra');extra.push({...label,...data});checkpoint();
     await page.screenshot({path:path.join(qaDir,[engine,lang,v.mode,slug(route)].join('-')+'.png')});
    }
    await context.close();
   }
 }
 }finally{await browser.close()}
}
main().then(()=>{const result=report();console.log(JSON.stringify(result,null,2));fs.writeFileSync(path.join(qaDir,'matrix.json'),JSON.stringify(result,null,2));checkpoint();process.exitCode=errors.length||result.pages.notRun||result.pages.fail||result.extra.fail||result.controls.fail?1:0}).catch(e=>{limitations.push({id:'fatal',detail:String(e)});const result=report();console.log(JSON.stringify(result,null,2));fs.writeFileSync(path.join(qaDir,'matrix.json'),JSON.stringify(result,null,2));process.exitCode=1});
