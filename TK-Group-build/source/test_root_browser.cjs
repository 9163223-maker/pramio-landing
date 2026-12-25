const fs=require('fs'),crypto=require('crypto'),path=require('path');const {chromium,webkit}=require('playwright');
const engine=process.env.TK_QA_ENGINE||'chromium',base=process.env.TK_QA_BASE||'http://127.0.0.1:8765/TK-Group/';
if(!['chromium','webkit'].includes(engine)||!/^http:\/\/(?:127\.0\.0\.1|localhost):\d+\/TK-Group\/$/.test(base))throw Error('Local QA browser only');
const dir=process.env.TK_QA_DIR||'qa-root-'+engine;fs.mkdirSync(dir,{recursive:true});
const packageManifestSha256=crypto.createHash('sha256').update(fs.readFileSync('TK-Group/ops/manifest.json')).digest('hex');
(async()=>{const b=await (engine==='webkit'?webkit:chromium).launch(engine==='webkit'?{headless:true}:{headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});let results=[],browserVersion=b.version();
try{for(const width of [390,1440])for(const variant of [{locale:'en-US',target:'ru'},{locale:'ru-RU',target:'ru'},{locale:'en-US',stored:'ar',target:'ar'}]){
 const ctx=await b.newContext({locale:variant.locale,viewport:{width,height:844},...(width<500?{isMobile:true,hasTouch:true}:{} )});
 if(variant.stored)await ctx.addInitScript(l=>{try{localStorage.setItem('tkgroup_lang',l)}catch{}},variant.stored);
 const p=await ctx.newPage();const errors=[],responses=[];p.on('pageerror',e=>errors.push(String(e)));p.on('response',r=>{if(r.url().includes('content.php?'))responses.push({url:r.url(),status:r.status()})});
 const direct=await p.request.get(base);const actual=crypto.createHash('sha256').update(await direct.body()).digest('hex');const expected=crypto.createHash('sha256').update(fs.readFileSync('TK-Group/ru/index.html')).digest('hex');
 await p.goto(base,{waitUntil:'commit'});await p.waitForURL(base+variant.target+'/',{waitUntil:'domcontentloaded',timeout:15000});await p.locator('h1').waitFor();await p.evaluate(async()=>await document.fonts.ready);
 const api=await p.request.get(base+'content.php?lang='+variant.target+'&page=');const j=await api.json();
 const fields=await p.evaluate(()=>({lang:document.documentElement.lang,h1:document.querySelector('h1').innerText,brand:document.querySelector('header .brand img').alt,scroll:document.documentElement.scrollWidth,viewport:document.documentElement.clientWidth,externalNav:[...document.querySelectorAll('header a')].filter(a=>a.href.includes('pramio.ru')&&!a.href.includes('/TK-Group/')).map(a=>a.href)}));
 const ok=direct.status()===200&&actual===expected&&api.ok()&&j.ok&&p.url()===base+variant.target+'/'&&fields.lang===variant.target&&fields.brand==='TK GROUP EXPORT'&&fields.scroll<=fields.viewport+1&&fields.externalNav.length===0&&errors.length===0;
 await p.screenshot({path:path.join(dir,'qa-root-'+engine+'-'+variant.locale+'-'+variant.target+'-'+width+'.png')});results.push({width,variant,pass:ok,status:direct.status(),actual,contentStatus:api.status(),browserResponses:responses,url:p.url(),fields,errors});await ctx.close();
}}
finally{await b.close()}const report={engine,browserVersion,packageManifestSha256,results};fs.writeFileSync(path.join(dir,'root.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));if(!results.every(x=>x.pass))process.exitCode=1;})().catch(e=>{console.error(e);process.exit(1);});
