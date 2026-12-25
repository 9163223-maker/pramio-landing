'use strict';
const q=(s,p=document)=>p.querySelector(s),qa=(s,p=document)=>Array.from(p.querySelectorAll(s));
const toggle=q('.mobile-toggle'),nav=q('.nav');
// Localization is a hint only. Explicit language selection always wins.
// Language links keep contextual query parameters (e.g. RFQ product/market)
// and anchors, but never redirect to a value supplied by a query parameter.
const locales=['en','ru','fa','hi','id','vi','ar'];
const localeRoot='/TK-Group/';
const countryLocales=/*TK_COUNTRY_LOCALE_MAP*/{};
const localeQuery=()=>{const p=new URLSearchParams(location.search);for(const key of ['lang','locale','language'])p.delete(key);return p};
let manualLocale=false;
qa('a[data-lang]').forEach(a=>{
 const locale=a.dataset.lang;if(!locales.includes(locale))return;
 try{const dest=new URL(a.href,location.href);if(dest.origin===location.origin&&dest.pathname.startsWith(localeRoot+locale+'/')){
   const current=localeQuery();for(const key of new Set(current.keys())){dest.searchParams.delete(key);for(const value of current.getAll(key))dest.searchParams.append(key,value)}
   if(location.hash)dest.hash=location.hash;a.href=dest.href;
 }}catch{}
 a.addEventListener('click',()=>{manualLocale=true;try{localStorage.setItem('tkgroup_lang',locale)}catch{}});
});
function browserLocale(){
 const prefs=Array.isArray(navigator.languages)&&navigator.languages.length?navigator.languages:[navigator.language||''];
 for(const tag of prefs){
   const parts=String(tag).split('-');const language=parts[0].toLowerCase();
   if(locales.includes(language))return language;
   const region=parts.slice(1).find(p=>/^[A-Za-z]{2}$/.test(p));
   if(region&&countryLocales[region.toUpperCase()])return countryLocales[region.toUpperCase()];
 }
 return 'en';
}
if([localeRoot,localeRoot+'index.html','/TK-Group'].includes(location.pathname)&&!/bot|crawl|spider|slurp|bingpreview|facebookexternalhit/i.test(navigator.userAgent||'')){
 const navigate=locale=>{if(manualLocale||!locales.includes(locale))return;const params=localeQuery().toString();location.replace(localeRoot+locale+'/'+(params?'?'+params:'')+location.hash)};
 let pref=null;try{pref=localStorage.getItem('tkgroup_lang')}catch{}
 if(locales.includes(pref))navigate(pref);
 else{
  const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),1000);
  fetch(localeRoot+'locale.php',{credentials:'same-origin',cache:'no-store',headers:{Accept:'application/json'},signal:controller.signal})
   .then(r=>r.ok?r.json():null).then(r=>navigate(r&&locales.includes(r.locale)?r.locale:browserLocale()))
   .catch(()=>navigate(browserLocale())).finally(()=>clearTimeout(timer));
 }
}
// Progressive catalogue search: use existing translations, not invented product codes.
const search=q('#product-search'),searchUI=q('[data-catalog-search]');
if(search&&searchUI){
 const normalise=value=>String(value||'').normalize('NFKC').toLowerCase().replace(/ё/g,'е').replace(/đ/g,'d').replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/[\u0640\u064B-\u065F\u0670\u200C]/g,'').normalize('NFD').replace(/(\p{Script=Latin})\p{M}+/gu,'$1').normalize('NFC').replace(/[-–—]/g,' ').trim();
 const productCards=qa('[data-product-card]'),clear=q('[data-catalog-clear]',searchUI),count=q('#product-search-count',searchUI),empty=q('#no-results');
 const format=new Intl.NumberFormat(document.documentElement.lang||'en');
 const updateSearch=()=>{const terms=normalise(search.value).split(/\s+/).filter(Boolean);let n=0;productCards.forEach(el=>{let aliases=[];try{const value=JSON.parse(el.dataset.searchAliases||'[]');if(Array.isArray(value))aliases=value.filter(v=>typeof v==='string')}catch{}if(!aliases.length)aliases=[(q('h3',el)?.textContent||'')+' '+(q('.card-index',el)?.textContent||'')];const found=aliases.some(alias=>{const index=normalise(alias);return terms.every(term=>index.includes(term))});el.hidden=!found;if(found)n++});if(empty)empty.hidden=n!==0;if(clear)clear.disabled=search.value.length===0;if(count)count.textContent=searchUI.dataset.countTemplate.replace('{n}',format.format(n)).replace('{total}',format.format(productCards.length));};
 search.addEventListener('input',updateSearch);clear?.addEventListener('click',()=>{search.value='';updateSearch();search.focus()});searchUI.hidden=false;updateSearch();
}
const map=q('.mapbox');if(map){let btns=qa('[data-route]',map),lines=qa('.route',map);const activate=b=>{const id=b.dataset.route;btns.forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.route===id)));lines.forEach(x=>x.classList.toggle('active',x.dataset.target===id));q('.mapdetail',map).textContent=b.dataset.detail;qa('[data-map-route]',map).forEach(c=>c.setAttribute('aria-pressed',String(c.dataset.mapRoute===id)))};btns.forEach(b=>b.addEventListener('click',()=>activate(b)));if(btns[0])activate(btns[0]);qa('[data-map-route]',map).forEach(c=>{const fn=()=>{const b=btns.find(x=>x.dataset.route===c.dataset.mapRoute);if(b)activate(b)};c.addEventListener('click',fn);c.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();fn()}})})}
// Canonical market context is a visitor's commercial interest, never their
// company country or a confirmed destination. All labels come from the page's
// generated locale map; the server independently validates the stable ID.
const rfqMarketLabels=(()=>{try{const x=JSON.parse(document.body.dataset.rfqMarkets||'{}');return x&&typeof x==='object'&&!Array.isArray(x)?x:{}}catch{return {}}})();
const rfqMarketAliases=(()=>{try{const x=JSON.parse(document.body.dataset.rfqMarketAliases||'{}');return x&&typeof x==='object'&&!Array.isArray(x)?x:{}}catch{return {}}})();
const validRfqMarket=id=>typeof id==='string'&&/^[a-z0-9-]+$/.test(id)&&Object.hasOwn(rfqMarketLabels,id)&&typeof rfqMarketLabels[id]==='string';
const marketParams=new URLSearchParams(location.search);
const relativeCataloguePath=path=>{const m=path.match(/^\/TK-Group\/(?:en|ru|fa|hi|id|vi|ar)\/(.*)$/);return m?m[1].replace(/\/$/,''):''};
function marketFromLegacy(value){
 if(typeof value!=='string')return '';
 const normalized=value.trim().normalize('NFKC').toLowerCase();
 if(validRfqMarket(normalized))return normalized;
 if(Object.hasOwn(rfqMarketAliases,normalized)&&validRfqMarket(rfqMarketAliases[normalized]))return rfqMarketAliases[normalized];
 const matches=Object.keys(rfqMarketLabels).filter(id=>validRfqMarket(id)&&rfqMarketLabels[id].trim().normalize('NFKC').toLowerCase()===normalized);
 return matches.length===1?matches[0]:'';
}
const routeMarketId=relativeCataloguePath(location.pathname).match(/^markets\/([a-z0-9-]+)$/)?.[1]||'';
const marketFromQuery=marketFromLegacy(marketParams.get('market'));
const activeRfqMarket=validRfqMarket(routeMarketId)?routeMarketId:marketFromQuery;
if(validRfqMarket(activeRfqMarket)){
 qa('a[href]').forEach(a=>{
  try{
   const dest=new URL(a.href,location.href);if(dest.origin!==location.origin)return;
   const relative=relativeCataloguePath(dest.pathname);
   const isCatalogue=/^products(?:\/[a-z0-9-]+)?$/.test(relative)||['grains','pulses','spices','oilseeds','vegetable-oils'].includes(relative);
   if(relative==='rfq'||isCatalogue||a.hasAttribute('data-lang')){
    dest.searchParams.set('market',activeRfqMarket);
    if(!dest.searchParams.has('source')&&(isCatalogue||relative==='rfq'||validRfqMarket(routeMarketId)))dest.searchParams.set('source','markets/'+activeRfqMarket);
    a.href=dest.href;
   }
  }catch{}
 });
}
qa('form[data-rfq]').forEach(form=>{
 const params=new URLSearchParams(location.search);
 const product=q('[name=product]',form);
 if(product&&params.has('product')&&Array.from(product.options).some(o=>o.value===params.get('product')))product.value=params.get('product');
 const initialProduct=product?.value||'';
 const source=q('[name=source]',form);
 source.value=(params.get('source')||location.pathname).slice(0,300);
 const market=q('[name=market_context]',form),marketBox=q('[data-rfq-market-context]',form),marketLabel=q('[data-rfq-market-label]',form);
 function setMarket(id){
  if(!market||!marketBox||!marketLabel)return;
  const selected=validRfqMarket(id)?id:'';
  market.value=selected;marketLabel.textContent=selected?rfqMarketLabels[selected]:'';marketBox.hidden=!selected;
 }
 if(market){setMarket(activeRfqMarket||market.value);q('[data-rfq-market-clear]',form)?.addEventListener('click',()=>{setMarket('');product?.focus()})}
 const type=q('[name=transport]',form),inc=q('[name=incoterms]',form);
 if(type&&inc){
  const update=()=>{const marine=type.value==='ship';Array.from(inc.options).forEach(o=>{if(['FOB','CFR','CIF'].includes(o.value))o.disabled=!marine});if(inc.selectedOptions[0]?.disabled)inc.value=''};
  type.addEventListener('change',update);update();
 }
 // Localized PDF UX. Native input remains present for no-JS submission.
 const attachment=q('[name=attachment]',form),fileUI=q('[data-rfq-file]',form),pickFile=q('[data-file-pick]',form),removeFile=q('[data-file-remove]',form),fileFeedback=q('#attachment-feedback',form);
 let fileValid=true;
 const syncFile=()=>{
  if(!attachment||!fileUI||!fileFeedback)return true;
  const chosen=attachment.files?.[0];fileValid=true;fileFeedback.className='small muted attachment-feedback';fileFeedback.replaceChildren();if(removeFile)removeFile.disabled=!chosen;
  if(!chosen){fileFeedback.textContent=fileUI.dataset.empty;pickFile?.removeAttribute('aria-invalid');return true;}
  let error='';if(!(chosen.type==='application/pdf'||((!chosen.type||chosen.type==='application/octet-stream')&&/\.pdf$/i.test(chosen.name))))error=fileUI.dataset.badType;else if(chosen.size<5||chosen.size>5*1024*1024)error=fileUI.dataset.badSize;
  const filename=document.createElement('bdi');filename.dir='auto';filename.textContent=chosen.name;
  const unit=chosen.size>=1024*1024?fileUI.dataset.mb:fileUI.dataset.kb;const divisor=chosen.size>=1024*1024?1024*1024:1024;const bytes=new Intl.NumberFormat(document.documentElement.lang||'en',{maximumFractionDigits:1}).format(chosen.size/divisor);
  fileFeedback.append(filename,document.createTextNode(' ('+bytes+' '+unit+')'));
  if(error){fileValid=false;fileFeedback.className='small attachment-feedback error';fileFeedback.append(document.createElement('br'),document.createTextNode(error));pickFile?.setAttribute('aria-invalid','true');}else pickFile?.removeAttribute('aria-invalid');
  return fileValid;
 };
 if(attachment&&fileUI&&pickFile&&removeFile){pickFile.addEventListener('click',()=>attachment.click());removeFile.addEventListener('click',()=>{attachment.value='';syncFile();pickFile.removeAttribute('aria-invalid');pickFile.focus()});attachment.addEventListener('change',syncFile);attachment.hidden=true;fileUI.hidden=false;syncFile();}
 // Native validation must be able to focus optional inputs if a visitor
 // entered an invalid value and subsequently collapsed the details.
 form.addEventListener('invalid',e=>{const details=e.target.closest('details[data-rfq-details]');if(details)details.open=true},true);
 form.addEventListener('submit',async e=>{
  e.preventDefault();if(!form.reportValidity()||form.dataset.submitting==='true')return;
  if(!syncFile()){const details=attachment?.closest('details');if(details)details.open=true;pickFile?.focus();return;}
  // Snapshot the submitted payload before disabling controls. A user must not
  // edit the form during a pending request and mistake unsent changes for saved data.
  const payload=new FormData(form);form.dataset.submitting='true';
  const editable=qa('input:not([type=hidden]),select,textarea,button[type=button]',form).filter(el=>!el.disabled);
  editable.forEach(el=>el.disabled=true);
  const button=q('[type=submit]',form),msg=q('.status-msg',form);button.disabled=true;button.setAttribute('aria-busy','true');msg.className='status-msg pending';msg.textContent=form.dataset.pending||'';
  const controller=new AbortController();
  // Attachments may legitimately take longer on an international uplink.
  const hasAttachment=Boolean(q('[name=attachment]',form)?.files?.length);
  const deadline=setTimeout(()=>controller.abort(),hasAttachment?120000:45000);
  let confirmedResponse=false;
  try{
   const res=await fetch(form.action,{method:'POST',body:payload,credentials:'same-origin',headers:{Accept:'application/json'},signal:controller.signal});
   const data=await res.json();confirmedResponse=typeof data?.ok==='boolean';if(!res.ok||!data.ok)throw Error(typeof data.code==='string'?data.code:'submit');
   msg.className='status-msg success';msg.textContent=form.dataset.success+' ';
   const reference=document.createElement('bdi');reference.dir='ltr';reference.textContent=String(data.reference||'');msg.append(reference);
   const originalSource=source.value,originalMarket=market?.value||'';
   form.reset();source.value=originalSource;if(product)product.value=initialProduct;setMarket(originalMarket);
   if(type)type.dispatchEvent(new Event('change'));
   const optional=q('details[data-rfq-details]',form);if(optional)optional.open=false;
   msg.focus();
  }catch(err){
   msg.className='status-msg error';let messages={};try{messages=JSON.parse(form.dataset.errors||'{}')}catch{}
   // An interrupted or malformed response is an unknown outcome, not a proven rejection.
   msg.textContent=!confirmedResponse||err.name==='AbortError'?(form.dataset.unconfirmed||form.dataset.error):(Object.hasOwn(messages,err.message)?messages[err.message]:form.dataset.error);msg.focus();
  }finally{clearTimeout(deadline);editable.forEach(el=>el.disabled=false);syncFile();button.disabled=false;button.removeAttribute('aria-busy');delete form.dataset.submitting}
 });
});
// Static-host compatibility only: the PHP renderer and JSON endpoint produce
// the same validated patch plan. A server-hydrated page skips this request.
// Explicit slot ownership replaces all generic selectors / raw CMS HTML.
(function(){
 if(document.documentElement.dataset.cmsRendered==='1')return;
 const path=location.pathname.replace(/^\/TK-Group\//,'').replace(/\/$/,'').split('/');
 const lang=document.documentElement.lang;if(path[0]===lang)path.shift();
 const page=path.join('/').replace(/index\.html$/,'').replace(/\/$/,'');
 if(!['ru','en','fa','hi','id','vi','ar'].includes(lang)||page==='admin.php')return;
 const mediaURL=v=>typeof v==='string'&&/^\/TK-Group\/media\.php\?id=[0-9a-f]{40}$/.test(v);
 fetch('/TK-Group/content.php?lang='+encodeURIComponent(lang)+'&page='+encodeURIComponent(page),{headers:{Accept:'application/json'},credentials:'same-origin'}).then(r=>r.ok?r.json():null).then(r=>{
  if(!r?.ok||!Array.isArray(r.patches))return;
  for(const p of r.patches){
   if(!p||typeof p.slot!=='string')continue;
   const k=p.slot,v=p.text;
   if((['title','description','route_note'].includes(k)||/^spec_(?:[0-9]|1[0-3])$/.test(k))&&typeof v==='string'&&v){
    const node=q('[data-cms-field="'+k+'"]');if(node){node.textContent=v;if(k==='route_note')node.hidden=false}continue;
   }
   if(k==='seo_title'&&typeof v==='string'&&v){document.title=v;q('meta[property="og:title"]')?.setAttribute('content',v);continue}
   if(k==='seo_description'&&typeof v==='string'&&v){q('meta[name="description"]')?.setAttribute('content',v);q('meta[property="og:description"]')?.setAttribute('content',v);continue}
   if(k==='photo'){
    const photo=q('img[data-cms-field="photo"]');
    if(photo){if(mediaURL(p.src)){photo.removeAttribute('srcset');photo.removeAttribute('sizes');photo.src=p.src}if(typeof p.alt==='string'&&p.alt.trim())photo.alt=p.alt}
    continue;
   }
   if(k==='document'&&mediaURL(p.href)){
    const doc=q('[data-cms-field="document"]');if(doc){const a=q('a',doc);if(a){a.href=p.href;if(typeof v==='string'&&v.trim())a.textContent=v;doc.hidden=false}}
   }
  }
 }).catch(()=>{});
})();

// Navigation and locale chooser have one shared controller.
const language=q('.lang');
if(toggle&&nav&&language){
 const shut=()=>{nav.classList.remove('open');toggle.setAttribute('aria-expanded','false')};
 toggle.addEventListener('click',()=>{const opened=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(opened));if(opened)language.open=false});
 // Native details toggle is dispatched asynchronously. Close the drawer before
 // the default summary activation opens the locale selector; toggle remains
 // the invariant for programmatic/native non-click opening.
 q('summary',language)?.addEventListener('click',()=>{if(!language.open)shut()});
 language.addEventListener('toggle',()=>{if(language.open)shut()});
 nav.addEventListener('click',e=>{if(e.target.closest('a'))shut()});
 document.addEventListener('click',e=>{if(!e.target.closest('.header')){language.open=false;shut()}});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(language.open){language.open=false;q('summary',language)?.focus()}else if(nav.classList.contains('open')){shut();toggle.focus()}}});
 matchMedia('(min-width: 1360px)').addEventListener('change',shut);
}
