// Real user activation: prove native details and mobile drawer never coexist, even at the mutation checkpoint before a queued toggle event. No sleeps to conceal a race.
const {chromium,webkit}=require('playwright');const fs=require('fs'),path=require('path'),crypto=require('crypto');
const engine=process.env.TK_QA_ENGINE||'chromium',base=process.env.TK_QA_BASE||'http://127.0.0.1:8765/TK-Group/';
if(!['chromium','webkit'].includes(engine)||!/^http:\/\/(?:127\.0\.0\.1|localhost):\d+\/TK-Group\/$/.test(base))throw Error('Local QA only');
const dir=process.env.TK_QA_DIR||'qa-nav-invariant-'+engine;fs.mkdirSync(dir,{recursive:true});
const packageManifestSha256=crypto.createHash('sha256').update(fs.readFileSync('TK-Group/ops/manifest.json')).digest('hex');
const results=[];
(async()=>{const b=await (engine==='webkit'?webkit:chromium).launch(engine==='webkit'?{headless:true}:{headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});const version=b.version();
try{for(const l of ['ru','fa','hi','id','vi','ar','en'])for(const width of [320,360,390,428]){
const ctx=await b.newContext({viewport:{width,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2,reducedMotion:'reduce'});
const p=await ctx.newPage();await p.goto(base+l+'/',{waitUntil:'domcontentloaded'});await p.evaluate(async()=>await document.fonts.ready);
await p.evaluate(()=>{window.__events=[];const nav=document.querySelector('.nav'),lang=document.querySelector('.lang'),toggle=document.querySelector('.mobile-toggle');const state=(type)=>window.__events.push({type,nav:nav.classList.contains('open'),lang:lang.open,expanded:toggle.getAttribute('aria-expanded'),t:performance.now()});new MutationObserver(()=>state('mutation')).observe(nav,{attributes:true,attributeFilter:['class']});new MutationObserver(()=>state('mutation')).observe(lang,{attributes:true,attributeFilter:['open']});lang.addEventListener('toggle',()=>state('native-toggle'));lang.querySelector('summary').addEventListener('click',()=>state('summary-click'))});
const toggle=p.locator('.mobile-toggle'),summary=p.locator('.lang summary');
for(let repeat=0;repeat<4;repeat++){
 await toggle.click();
 const before=await p.evaluate(()=>({nav:document.querySelector('.nav').classList.contains('open'),lang:document.querySelector('.lang').open}));
 const method=['click','Enter','Space','click'][repeat];
 if(method==='click')await summary.click();else{await summary.focus();await p.keyboard.press(method)}
 const immediate=await p.evaluate(()=>({nav:document.querySelector('.nav').classList.contains('open'),lang:document.querySelector('.lang').open,aria:document.querySelector('.mobile-toggle').getAttribute('aria-expanded')}));
 await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 const trace=await p.evaluate(()=>window.__events.splice(0));
 const overlap=trace.filter(e=>e.nav&&e.lang);
 const pass=before.nav&&!before.lang&&!immediate.nav&&immediate.lang&&immediate.aria==='false'&&overlap.length===0;
 await toggle.click();
 const switched=await p.evaluate(()=>({nav:document.querySelector('.nav').classList.contains('open'),lang:document.querySelector('.lang').open,aria:document.querySelector('.mobile-toggle').getAttribute('aria-expanded')}));
 await summary.click();
 const switchedAgain=await p.evaluate(()=>({nav:document.querySelector('.nav').classList.contains('open'),lang:document.querySelector('.lang').open,aria:document.querySelector('.mobile-toggle').getAttribute('aria-expanded')}));
 await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 const rapidTrace=await p.evaluate(()=>window.__events.splice(0));
 const rapidOverlap=rapidTrace.filter(e=>e.nav&&e.lang);
 const rapidPass=switched.nav&&!switched.lang&&switched.aria==='true'&&!switchedAgain.nav&&switchedAgain.lang&&switchedAgain.aria==='false'&&rapidOverlap.length===0;
 results.push({lang:l,width,repeat,method,before,immediate,overlap,rapidOverlap,switched,switchedAgain,pass:pass&&rapidPass,trace:pass&&rapidPass?undefined:[...trace,...rapidTrace]});
 await p.keyboard.press('Escape');
}
await ctx.close();
}}
finally{await b.close()}
const report={engine,browserVersion:version,packageManifestSha256,attempted:results.length,pass:results.filter(r=>r.pass).length,fail:results.filter(r=>!r.pass).length,immediateOverlap:results.filter(r=>r.immediate.nav&&r.immediate.lang).length,observedOverlap:results.filter(r=>r.overlap.length>0||r.rapidOverlap.length>0).length,results};
fs.writeFileSync(path.join(dir,'nav-invariant.json'),JSON.stringify(report,null,2));console.log(JSON.stringify({...report,results:undefined},null,2));if(report.fail||report.attempted!==112)process.exitCode=1;
})().catch(e=>{console.error(e);process.exit(1)});
