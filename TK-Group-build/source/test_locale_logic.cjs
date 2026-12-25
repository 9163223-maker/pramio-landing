// Deterministic JS unit coverage of the generated localization block. The
// separate Playwright integration checks the whole live page and browser UI.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const app=fs.readFileSync('TK-Group/assets/app.js','utf8');
const end=app.indexOf("const search=q('#product-search')");
assert.ok(end>0,'localized module boundary');
const code=app.slice(0,end);
const map=JSON.parse(fs.readFileSync('TK-Group/ops/locale-map.json','utf8'));
assert.deepEqual([map.RU,map.IR,map.IN,map.ID,map.VN,map.AE],['ru','fa','hi','id','vi','ar']);assert.ok(!code.includes('countryLocales='),'no duplicated browser country map');
let tests=1;
function scenario({path='/TK-Group/',pref=null,language='en-US',agent='Mozilla/5.0',result=null,reject=false,manual=null,query='',hash=''}) {
 let redirected=null,calls=0,written=null,manualHandler;const linkLang=manual||'ar';
 const link={dataset:{lang:linkLang},href:'http://localhost:8773/TK-Group/'+linkLang+'/rfq/',addEventListener:(name,fn)=>{if(name==='click')manualHandler=fn}};
 const target='http://localhost:8773'+path+query+hash;
 const location={href:target,origin:'http://localhost:8773',pathname:path,search:query,hash,replace:v=>{redirected=v}};
 const ctx={URL,URLSearchParams,AbortController,setTimeout,clearTimeout,location,navigator:{language,languages:[language],userAgent:agent},
 document:{querySelector:()=>null,querySelectorAll:s=>s==='a[data-lang]'?[link]:[]},
 localStorage:{getItem:()=>pref,setItem:(k,v)=>{written=v}},
 fetch:()=>{calls++;return reject?Promise.reject(Error('network error')):Promise.resolve({ok:true,json:()=>Promise.resolve(result)})}};
 vm.runInNewContext(code,ctx);
 if(manual)manualHandler();
 return new Promise(resolve=>setTimeout(()=>resolve({redirected,calls,written,link:link.href}),10));
}
(async()=>{
 let x=await scenario({language:'en-US',result:{country:'IR',locale:'fa'},query:'?product=wheat-3&source=%2Fqa&market=India&locale=ru',hash:'#main'});
 assert.deepEqual([x.redirected,x.calls,x.written],['/TK-Group/fa/?product=wheat-3&source=%2Fqa&market=India#main',1,null]);tests++;
 x=await scenario({pref:'ru',result:{locale:'fa'},query:'?market=Iran',hash:'#main'});
 assert.deepEqual([x.redirected,x.calls,x.written],['/TK-Group/ru/?market=Iran#main',0,null]);tests++;
 x=await scenario({path:'/TK-Group/en/rfq/',pref:'ru',manual:'ar',query:'?product=wheat-3&market=Iran&source=%2Fqa',hash:'#main'});
 assert.deepEqual([x.redirected,x.calls,x.written,x.link],[null,0,'ar','http://localhost:8773/TK-Group/ar/rfq/?product=wheat-3&market=Iran&source=%2Fqa#main']);tests++;
 x=await scenario({manual:'id',result:{locale:'fa'}});assert.deepEqual([x.redirected,x.calls,x.written],[null,1,'id']);tests++;
 for(const [language,locale] of [['mr-IN','ru'],['de-DE','ru'],['ru-RU','ru'],['kk-KZ','ru'],['uz-UZ','ru'],['en-IN','ru']]){
  x=await scenario({language,result:{country:null,locale:null}});assert.deepEqual([x.redirected,x.calls,x.written],['/TK-Group/'+locale+'/',language==='ru-RU'?0:1,null]);tests++;
 }
 x=await scenario({language:'ru-RU',result:{country:'US',locale:'en'}});assert.deepEqual([x.redirected,x.calls],['/TK-Group/ru/',0]);tests++;
 x=await scenario({language:'ru-RU',pref:'fa',result:{locale:'en'}});assert.deepEqual([x.redirected,x.calls],['/TK-Group/fa/',0]);tests++;
 x=await scenario({agent:'Googlebot/2.1',result:{locale:'fa'}});assert.deepEqual([x.redirected,x.calls],[null,0]);tests++;
 x=await scenario({language:'vi-VN',result:{locale:'https://evil.invalid/'}});assert.equal(x.redirected,'/TK-Group/ru/');tests++;
 x=await scenario({language:'fa-IR',reject:true});assert.equal(x.redirected,'/TK-Group/ru/');tests++;
 console.log('Generated locale JavaScript unit PASS '+tests+' scenarios, canonical server country map and browser preference');
})().catch(e=>{console.error(e);process.exit(1)});
