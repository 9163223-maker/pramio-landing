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
const search=q('#product-search');if(search){search.addEventListener('input',()=>{let term=search.value.trim().toLocaleLowerCase(),n=0;qa('[data-product-card]').forEach(el=>{let found=(q('h3',el)?.textContent+' '+(q('.card-index',el)?.textContent||'')).toLocaleLowerCase().includes(term);el.hidden=!found;if(found)n++});q('#no-results').hidden=n!==0})}
const map=q('.mapbox');if(map){let btns=qa('[data-route]',map),lines=qa('.route',map);const activate=b=>{const id=b.dataset.route;btns.forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.route===id)));lines.forEach(x=>x.classList.toggle('active',x.dataset.target===id));q('.mapdetail',map).textContent=b.dataset.detail;qa('[data-map-route]',map).forEach(c=>c.setAttribute('aria-pressed',String(c.dataset.mapRoute===id)))};btns.forEach(b=>b.addEventListener('click',()=>activate(b)));if(btns[0])activate(btns[0]);qa('[data-map-route]',map).forEach(c=>{const fn=()=>{const b=btns.find(x=>x.dataset.route===c.dataset.mapRoute);if(b)activate(b)};c.addEventListener('click',fn);c.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();fn()}})})}
qa('form[data-rfq]').forEach(form=>{let params=new URLSearchParams(location.search);let product=q('[name=product]',form);if(product&&params.has('product')&&Array.from(product.options).some(o=>o.value===params.get('product')))product.value=params.get('product');let country=q('[name=country]',form);if(country&&params.has('market'))country.value=params.get('market').slice(0,80);q('[name=source]',form).value=(params.get('source')||location.pathname).slice(0,300);let type=q('[name=transport]',form),inc=q('[name=incoterms]',form);if(type&&inc){let update=()=>{let marine=type.value==='ship';Array.from(inc.options).forEach(o=>{if(['FOB','CFR','CIF'].includes(o.value))o.disabled=!marine});if(inc.selectedOptions[0]?.disabled)inc.value=''};type.addEventListener('change',update);update()}form.addEventListener('submit',async e=>{e.preventDefault();if(!form.reportValidity()||form.dataset.submitting==='true')return;form.dataset.submitting='true';let button=q('[type=submit]',form),msg=q('.status-msg',form);button.disabled=true;msg.textContent='';msg.className='status-msg';try{const res=await fetch(form.action,{method:'POST',body:new FormData(form),credentials:'same-origin',headers:{Accept:'application/json'}});const data=await res.json();if(!res.ok||!data.ok)throw Error(typeof data.code==='string'?data.code:'submit');msg.classList.add('success');msg.textContent=form.dataset.success+' ';const reference=document.createElement('bdi');reference.dir='ltr';reference.textContent=String(data.reference||'');msg.append(reference);let source=q('[name=source]',form).value;form.reset();q('[name=source]',form).value=source;if(type)type.dispatchEvent(new Event('change'));msg.focus()}catch(err){msg.classList.add('error');let messages={};try{messages=JSON.parse(form.dataset.errors||'{}')}catch{}msg.textContent=Object.hasOwn(messages,err.message)?messages[err.message]:form.dataset.error;msg.focus()}finally{button.disabled=false;delete form.dataset.submitting}})});
(function(){
 const path=location.pathname.replace(/^\/TK-Group\//,'').replace(/\/$/,'').split('/');
 const lang=document.documentElement.lang;if(path[0]===lang)path.shift();
 const page=path.join('/').replace(/index\.html$/,'').replace(/\/$/,'');
 if(!['ru','en','fa','hi','id','vi','ar'].includes(lang)||page==='admin.php')return;
 const mediaURL=v=>typeof v==='string'&&/^\/TK-Group\/media\.php\?id=[0-9a-f]{40}$/.test(v);
 fetch('/TK-Group/content.php?lang='+encodeURIComponent(lang)+'&page='+encodeURIComponent(page),{headers:{Accept:'application/json'},credentials:'same-origin'}).then(r=>r.ok?r.json():null).then(r=>{
  if(!r?.ok||!r.content)return;const c=r.content;
  for(const [k,v] of Object.entries(c)){
   if(typeof v!=='string'||!v)continue;
   const node=k==='title'?q('main h1'):k==='description'?q('.pagehead p,.hero p'):k.startsWith('spec_')?qa('.specrow span+span')[Number(k.slice(5))]:k==='route_note'?q('[data-cms-route-note]'):null;
   if(node){node.textContent=v;node.hidden=false}
  }
  if(typeof c.seo_title==='string'&&c.seo_title){document.title=c.seo_title;q('meta[property="og:title"]')?.setAttribute('content',c.seo_title)}
  if(typeof c.seo_description==='string'&&c.seo_description){q('meta[name="description"]')?.setAttribute('content',c.seo_description);q('meta[property="og:description"]')?.setAttribute('content',c.seo_description)}
  const photo=q('main img.productimage');
  if(photo){if(mediaURL(c.photo)){photo.removeAttribute('srcset');photo.removeAttribute('sizes');photo.src=c.photo}if(typeof c.photo_alt==='string'&&c.photo_alt.trim())photo.alt=c.photo_alt}
  const doc=q('[data-cms-document]');if(doc&&mediaURL(c.document)){const a=q('a',doc);a.href=c.document;if(typeof c.document_label==='string'&&c.document_label.trim())a.textContent=c.document_label;doc.hidden=false}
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
