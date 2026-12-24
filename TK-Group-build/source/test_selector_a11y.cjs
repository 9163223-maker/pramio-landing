// Direct WCAG 2.5.3 label-in-name rule; actual packaged renderer, not DOM surgery.
const {chromium,webkit}=require('playwright'),fs=require('fs'),crypto=require('crypto'),path=require('path');
const e=process.env.TK_QA_ENGINE||'chromium',base=process.env.TK_QA_BASE||'http://127.0.0.1:8765/TK-Group/',axePath=process.env.TK_AXE_SOURCE||require.resolve('axe-core/axe.min.js');
if(!['chromium','webkit'].includes(e)||!/^http:\/\/(127\.0\.0\.1|localhost):\d+\/TK-Group\/$/.test(base))throw Error('Use disposable local renderer');
const out=process.env.TK_QA_DIR||'qa-selector-a11y',langs=process.env.TK_QA_LANG?.split(',')||['en','ru','fa','hi','id','vi','ar'];
fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await(e==='webkit'?webkit:chromium).launch(e==='webkit'?{headless:true}:{headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});const rows=[];try{for(const l of langs)for(const w of [320,390,1440]){
 const p=await b.newPage({viewport:{width:w,height:w===1440?900:844},...(w===1440?{}:{isMobile:true,hasTouch:true})});
 const r=await p.goto(base+l+'/rfq/',{waitUntil:'domcontentloaded'});if(!r?.ok())throw Error('Actual navigation failed');
 await p.addScriptTag({path:axePath});
 const violations=await p.evaluate(async()=>{const x=await axe.run({runOnly:{type:'rule',values:['label-content-name-mismatch']}});return x.violations.flatMap(v=>v.nodes.map(n=>({target:n.target,html:n.html,failureSummary:n.failureSummary})))});
 rows.push({lang:l,width:w,violations});await p.close();
 }}finally{await b.close()}const report={engine:e,fingerprint:crypto.createHash('sha256').update(fs.readFileSync('TK-Group/ops/manifest.json')).digest('hex'),expected:langs.length*3,rows};fs.writeFileSync(path.join(out,'selector-a11y.json'),JSON.stringify(report,null,2));console.log(e+' label-in-name '+rows.filter(r=>!r.violations.length).length+'/'+report.expected);if(rows.length!==report.expected||rows.some(r=>r.violations.length))process.exitCode=1;})().catch(e=>{console.error(e);process.exit(1)});
