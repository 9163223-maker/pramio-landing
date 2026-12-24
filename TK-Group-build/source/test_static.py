from pathlib import Path
from urllib.parse import urlsplit,unquote
from lxml import html,etree
import json
from content import *
from build import ROOT,ALL,BASE
errors=[];links=0;pages=0;forms=0;products=0;maps=0;images=0
for lang in LANGS:
 for r in ALL:
  f=ROOT/lang/r/'index.html';pages+=1
  if not f.exists():errors.append(f'missing {f}');continue
  doc=html.parse(str(f));root=doc.getroot()
  if root.get('lang')!=lang or root.get('dir')!=('rtl' if lang in ['fa','ar'] else 'ltr'):errors.append(f'lang/dir {f}')
  if len(doc.xpath('//h1'))!=1:errors.append(f'h1 {f}')
  if len(doc.xpath('//link[@rel="alternate"]'))!=8:errors.append(f'hreflang {f}')
  if not doc.xpath('//link[@rel="canonical"]'):errors.append(f'canonical {f}')
  for e in doc.xpath('//*[@href or @src or @action]'):
   for attr in ['href','src','action']:
    value=e.get(attr)
    if not value:continue
    if value.startswith(BASE):
     links+=1;path=unquote(urlsplit(value).path[len(BASE):]);resolved=ROOT/path
     if resolved.is_dir():resolved=resolved/'index.html'
     if not resolved.exists():errors.append(f'broken {r} {lang} {value}')
   if e.tag=='img':
    images+=1
    if not e.get('alt'):errors.append(f'no image alt {r} {lang}')
  for form in doc.xpath('//form[@data-rfq]'):
   forms+=1;names={e.get('name') for e in form.xpath('.//*[@name]')}
   req={'company','name','country','email','phone','whatsapp','product','volume','requirements','attachment','consent','language','source'}
   if not req<=names:errors.append(f'form missing fields {r} {lang} {req-names}')
   if len(form.xpath('.//select[@name="product"]/option'))!=18:errors.append(f'bad products select {r} {lang}')
  if r.startswith('products/'):
   products+=1
   if not doc.xpath('//a[contains(@href,"?product=")]'):errors.append(f'missing product RFQ {r} {lang}')
  if doc.xpath('//*[@class="mapbox"]'):maps+=1
  ids=[e.get('id') for e in doc.xpath('//*[@id]')]
  if len(set(ids))!=len(ids):errors.append(f'duplicate ID {r} {lang}')
sitemap=etree.parse(str(ROOT/'sitemap.xml'))
if len(sitemap.getroot())!=420:errors.append('sitemap count mismatch')
print(json.dumps({'pages':pages,'internal_link_checks':links,'image_tags':images,'forms':forms,'product_pages':products,'interactive_maps':maps,'errors':errors[:50],'error_count':len(errors)},ensure_ascii=False,indent=2))
assert not errors
