// Deterministic unit tests of the generated market journey block; live
// Playwright tests exercise actual click paths in the complete pages.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const app=fs.readFileSync('TK-Group/assets/app.js','utf8');
const start=app.indexOf('// Canonical market context is');
const end=app.indexOf('\n(function(){',start);
assert.ok(start>=0&&end>start);
const logic=app.slice(start,end);
const unescape=s=>s.replaceAll('&quot;','"').replaceAll('&#x27;',"'").replaceAll('&amp;','&').replaceAll('&lt;','<').replaceAll('&gt;','>');
function datasets(lang='en'){
 const html=fs.readFileSync('TK-Group/'+lang+'/rfq/index.html','utf8');
 return {rfqMarkets:unescape(html.match(/data-rfq-markets="([^"]*)"/)[1]),rfqMarketAliases:unescape(html.match(/data-rfq-market-aliases="([^"]*)"/)[1])};
}
function simulate({lang='en',path='rfq/',query='',links=[],form=true,supplier=false}){
 const href='http://localhost/TK-Group/'+lang+'/'+path+query;
 const u=new URL(href);const candidates=links.map(([href,locale])=>({href:new URL(href,u).href,hasAttribute:k=>k==='data-lang'&&!!locale}));
 const fields={product:{value:'',options:[{value:'wheat-3'},{value:'chickpeas'}],focus:()=>{}},country:{value:''},destination:{value:''},source:{value:''}};
 if(!supplier)fields.market_context={value:''};
 const box={hidden:true},label={textContent:''},clear={addEventListener:(event,fn)=>clear.click=fn};
 const events={};
 const fakeForm={addEventListener:(event,fn)=>events[event]=fn};
 const context={URL,URLSearchParams,location:{href:u.href,origin:u.origin,pathname:u.pathname,search:u.search},document:{body:{dataset:datasets(lang)}},
 q:(selector)=>{const m=selector.match(/^\[name=([a-z_]+)\]$/);if(m)return fields[m[1]]||null;if(selector==='[data-rfq-market-context]')return box;if(selector==='[data-rfq-market-label]')return label;if(selector==='[data-rfq-market-clear]')return clear;return null},
 qa:selector=>selector==='a[href]'?candidates:selector==='form[data-rfq]'&&form?[fakeForm]:[]};
 vm.runInNewContext(logic,context);return {links:candidates.map(a=>new URL(a.href)),fields,box,label,clear,events};
}
let pass=0;
let x=simulate({path:'markets/india/',form:false,links:[['/TK-Group/en/products/wheat-3/'],['/TK-Group/en/pulses/'],['/TK-Group/en/rfq/?source=markets%2Findia'],['/TK-Group/en/markets/iran/'],['https://wa.me/79219163223'],['/TK-Group/ru/markets/india/',true]]});
for(const i of [0,1,2,5])assert.equal(x.links[i].searchParams.get('market'),'india');
for(const i of [3,4])assert.equal(x.links[i].searchParams.get('market'),null);
assert.equal(x.links[0].searchParams.get('source'),'markets/india');pass++;
x=simulate({path:'products/wheat-3/',query:'?market=india&source=markets%2Findia',form:false,links:[['/TK-Group/en/rfq/?product=wheat-3&source=products%2Fwheat-3'],['/TK-Group/fa/products/wheat-3/?market=india&source=markets%2Findia',true]]});
assert.equal(x.links[0].searchParams.get('market'),'india');assert.equal(x.links[0].searchParams.get('source'),'products/wheat-3');assert.equal(x.links[0].searchParams.get('product'),'wheat-3');pass++;
for(const [lang,raw] of [['en','India'],['en','Индия'],['fa','هند'],['ar','الهند'],['hi','भारत'],['vi','Ấn Độ'],['id','India'],['ru','india']]){
 x=simulate({lang,query:'?product=wheat-3&market='+encodeURIComponent(raw)+'&source=products%2Fwheat-3'});
 assert.equal(x.fields.product.value,'wheat-3');assert.equal(x.fields.market_context.value,'india');assert.equal(x.fields.country.value,'');assert.equal(x.fields.destination.value,'');assert.equal(x.fields.source.value,'products/wheat-3');assert.equal(x.box.hidden,false);assert.equal(x.label.textContent,JSON.parse(datasets(lang).rfqMarkets).india);
 x.clear.click();assert.equal(x.fields.market_context.value,'');assert.equal(x.box.hidden,true);pass++;
}
x=simulate({query:'?market=unknown-market&source=markets%2Findia'});
assert.equal(x.fields.market_context.value,'');assert.equal(x.fields.country.value,'');assert.equal(x.fields.destination.value,'');assert.equal(x.fields.source.value,'markets/india');assert.equal(x.box.hidden,true);pass++;
x=simulate({path:'suppliers/',query:'?market=india',supplier:true});
assert.equal(x.fields.market_context,undefined);assert.equal(x.fields.country.value,'');pass++;
console.log('Generated RFQ journey logic PASS '+pass+' scenarios; legacy labels and stable market context never fill company country/destination');
