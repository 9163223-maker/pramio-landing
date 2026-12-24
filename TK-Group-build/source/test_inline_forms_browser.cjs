/* Actual local buyer/supplier submissions through UI and server renderer.
 * Uses isolated disposable data per locale/engine, never a production URL.
 * All recipients use reserved .test addresses. No worker/mail delivery is run.
 */
const {chromium,webkit}=require('playwright');
const {spawn,execFileSync}=require('child_process');
const fs=require('fs'),os=require('os'),path=require('path'),crypto=require('crypto');
const engine=process.env.TK_QA_ENGINE||'chromium';
if(!['chromium','webkit'].includes(engine))throw Error('Invalid engine');
const dir=process.env.TK_QA_DIR||'qa-forms-'+engine;
fs.mkdirSync(dir,{recursive:true});
const manifest=crypto.createHash('sha256').update(fs.readFileSync('TK-Group/ops/manifest.json')).digest('hex');
const locales=['en','ru','ar'];
const port=Number(process.env.TK_QA_FORMS_PORT||8780);if(!Number.isInteger(port)||port<1024||port>65535)throw Error('Invalid port');
const base='http://127.0.0.1:'+port+'/TK-Group/';
const pdf=(()=>{let s='%PDF-1.4\n', offsets=[];['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 100] >>'].forEach((o,i)=>{offsets.push(Buffer.byteLength(s));s+=(i+1)+' 0 obj\n'+o+'\nendobj\n'});const xref=Buffer.byteLength(s);return Buffer.from(s+'xref\n0 4\n0000000000 65535 f \n'+offsets.map(v=>String(v).padStart(10,'0')+' 00000 n \n').join('')+'trailer\n<< /Root 1 0 R /Size 4 >>\nstartxref\n'+xref+'\n%%EOF\n')})();
const report={engine,packageManifestSha256:manifest,expected:6,results:[],readback:[],errors:[]};
function passes(x,msg){if(!x)throw Error(msg)}
async function run(){
 const b=await (engine==='webkit'?webkit:chromium).launch(engine==='webkit'?{headless:true}:{headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 report.browserVersion=b.version();
 for(const lang of locales){
   const privateDir=fs.mkdtempSync(path.join(os.tmpdir(),'tk-r005-qa-forms-'));
   const php=spawn('php',['-S','127.0.0.1:'+port,'-t','.', 'source/qa_router.php'],{env:{...process.env,TK_PRIVATE_DIR:privateDir,TK_MANAGER_EMAIL:'',TK_FROM_EMAIL:''},stdio:['ignore','ignore','ignore']});
   const context=await b.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2});
   const page=await context.newPage();const refs=[];
   try{
    let ready=false;
    for(let i=0;i<30;i++){try{const resp=await page.request.get(base+lang+'/');ready=resp.ok()&&resp.headers()['cache-control']==='no-cache';if(ready)break}catch{}await new Promise(r=>setTimeout(r,100))}
    passes(ready,'local real renderer failed to start');
    for(const route of ['buyers','markets/india']){
      const row={lang,route,pass:false};
      try{
       const r=await page.goto(base+lang+'/'+route+'/',{waitUntil:'domcontentloaded'});passes(r.status()===200&&r.headers()['cache-control']==='no-cache','actual renderer');
       if(route.startsWith('markets/')){
        passes(await page.locator('form[data-rfq]').count()===0,'duplicate inline market form');
        const a=page.locator('main a[href*="/rfq/"]').first(),link=new URL(await a.getAttribute('href'),base);
        passes(link.searchParams.get('market')==='india'&&link.searchParams.get('source')===route,'market CTA context');
        await Promise.all([page.waitForURL(u=>u.pathname.endsWith('/rfq/')),a.click()]);
       }
       const f=page.locator('form[data-rfq]'),field=n=>f.locator('[name='+n+']');
       const originalSource=await field('source').inputValue();passes(await field('market_context').inputValue()===(route.startsWith('markets/')?'india':'')&&await field('country').inputValue()===''&&await field('destination').inputValue()==='','correct market context without invented destination');
       const expected=await f.evaluate(e=>({success:e.dataset.success,errors:JSON.parse(e.dataset.errors||'{}')}));
       const status=f.locator('.status-msg'),submit=f.locator('[type=submit]');
       for(const [k,v] of Object.entries({company:'Browser QA only',name:'Local QA',country:'Test',email:'qa-'+lang+'-'+route.replaceAll('/','-')+'@example.test',volume:'22',['destination']:'Test destination'}))await field(k).fill(v);
       await field('product').selectOption('wheat-3');await field('consent').check();
       const optional=f.locator('details[data-rfq-details]');if(await optional.count()){await optional.locator('summary').click();passes(await optional.evaluate(e=>e.open),'optional RFQ detail did not open');}
       await field('attachment').setInputFiles({name:'bad.pdf',mimeType:'application/pdf',buffer:Buffer.from('not a PDF')});
       const [invalid]=await Promise.all([page.waitForResponse(r=>r.url().endsWith('/api.php')&&r.request().method()==='POST'),submit.click()]);
       const bad=await invalid.json();passes(invalid.status()===422&&!bad.ok,'invalid PDF accepted '+invalid.status());
       await f.locator('.status-msg.error').waitFor({state:'visible'});passes(await status.evaluate(e=>e.classList.contains('error')),'missing visible error');
       passes((await status.textContent())===(expected.errors[bad.code]||await f.getAttribute('data-error')),'error localization mismatch');
       passes(await field('company').inputValue()==='Browser QA only','failed submit erased fields');
       row.errorCode=bad.code;await status.scrollIntoViewIfNeeded();await page.screenshot({path:path.join(dir,lang+'-'+route.replaceAll('/','-')+'-error.png')});
       await field('attachment').setInputFiles({name:'specification.pdf',mimeType:'application/pdf',buffer:pdf});
       const [ok]=await Promise.all([page.waitForResponse(r=>r.url().endsWith('/api.php')&&r.request().method()==='POST'),submit.click()]);
       const result=await ok.json();passes(ok.status()===201&&result.ok&&result.reference.startsWith('RFQ-'),'successful submit not created');
       await f.locator('.status-msg.success').waitFor({state:'visible'});passes(await status.evaluate(e=>e.classList.contains('success')),'missing visible success');
       passes((await status.textContent())===expected.success+' '+result.reference,'success localization mismatch');
       passes(await status.locator('bdi').getAttribute('dir')==='ltr','reference bidi isolation');
       passes(await field('company').inputValue()===''&&(await field('source').inputValue())===originalSource,'reset/source state');
       passes(await submit.isEnabled(),'submit remained disabled');
       row.reference=result.reference;refs.push(result.reference);await status.scrollIntoViewIfNeeded();await page.screenshot({path:path.join(dir,lang+'-'+route.replaceAll('/','-')+'-success.png')});
       row.pass=true;
      }catch(e){row.error=String(e);report.errors.push({...row});}
      report.results.push(row);
      fs.writeFileSync(path.join(dir,'forms.partial.json'),JSON.stringify(report,null,2));
    }
    const rows=JSON.parse(execFileSync('php',['-r','$db=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");echo json_encode($db->query("SELECT reference,kind,language,attachment,source,payload FROM requests ORDER BY id")->fetchAll(PDO::FETCH_ASSOC));'],{env:{...process.env,TK_PRIVATE_DIR:privateDir},encoding:'utf8'}));
    const uploaded=fs.readdirSync(path.join(privateDir,'uploads'));
    const ok=rows.length===2&&rows.every(r=>r.language===lang&&refs.includes(r.reference)&&uploaded.includes(r.attachment)&&fs.readFileSync(path.join(privateDir,'uploads',r.attachment)).equals(pdf))&&uploaded.length===2&&rows.every((r,i)=>r.kind==='buyer'&&(i===1?JSON.parse(r.payload).market_context==='india':!Object.hasOwn(JSON.parse(r.payload),'market_context'))&&(i!==1||r.source==='markets/india'));
    report.readback.push({lang,pass:ok,rows:rows.length,files:uploaded.length});
    if(!ok)report.errors.push({lang,id:'database-PDF-readback'});
   }catch(e){report.errors.push({lang,id:'locale-run',error:String(e)})}
   finally{await context.close();php.kill();await new Promise(r=>{if(php.exitCode!==null||php.signalCode!==null)r();else php.once('exit',r)});fs.rmSync(privateDir,{recursive:true,force:true})}
 }
 await b.close();
}
run().catch(e=>report.errors.push({id:'fatal',error:String(e)})).finally(()=>{report.pass=report.results.filter(r=>r.pass).length;report.readbackPass=report.readback.filter(r=>r.pass).length;fs.writeFileSync(path.join(dir,'forms.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));process.exitCode=report.errors.length||report.pass!==report.expected||report.readbackPass!==3?1:0;});
