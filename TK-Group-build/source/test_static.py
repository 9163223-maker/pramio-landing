from pathlib import Path
from urllib.parse import urlsplit,unquote
from lxml import html,etree
from collections import Counter
import json
from content import *
from build import ROOT,ALL,BASE,ORIGIN,LOW_VALUE,PRODUCT_PHOTOS,SPEC_INDEX
assert set(PRODUCT_PHOTOS)==set(PRODS), 'missing category illustration'
credits=json.loads((ROOT/'assets/img/credits.json').read_text())
assert all(v in credits and credits[v].get('license') and (ROOT/'assets/img'/f'{v}.webp').is_file() for v in PRODUCT_PHOTOS.values()), 'missing licensed visual'
errors=[];links=0;pages=0;forms=0;products=0;maps=0;images=0;descs=[];titles=[];indexable=set()
for lang in LANGS:
 for r in ALL:
  f=ROOT/lang/r/'index.html';pages+=1
  if not f.exists():errors.append(f'missing {f}');continue
  doc=html.parse(str(f));root=doc.getroot(); label=f'{lang}/{r}'
  def check(condition,msg):
   if not condition: errors.append(f'{label}: {msg}')
  check(root.get('lang')==lang and root.get('dir')==('rtl' if lang in ['fa','ar'] else 'ltr'),'lang/dir')
  check(len(doc.xpath('//h1'))==1,'h1')
  controls=doc.xpath('//*[@class="cardlink" or contains(concat(" ",normalize-space(@class)," ")," button ") or @class="mobile-toggle"]')
  check(not any(any(c in e.text_content() for c in '↗↖☰◎▾') for e in controls),'decorative Unicode arrow')
  expected=ORIGIN+BASE+lang+'/'+(r+'/' if r else '')
  check(doc.xpath('//link[@rel="canonical"]/@href')==[expected],'canonical')
  alt={e.get('hreflang'):e.get('href') for e in doc.xpath('//link[@rel="alternate"]')}
  check(alt=={**{a:ORIGIN+BASE+a+'/'+(r+'/' if r else '') for a in LANGS},'x-default':ORIGIN+BASE+'en/'+(r+'/' if r else '')},'hreflang targets')
  desc=doc.xpath('//meta[@name="description"]/@content')
  check(len(desc)==1 and bool(desc[0].strip()),'description missing')
  descs.extend(desc);titles.extend(doc.xpath('//title/text()'))
  noindex='noindex' in ' '.join(doc.xpath('//meta[@name="robots"]/@content'))
  check(noindex==(r in LOW_VALUE),'index intent')
  if not noindex:indexable.add(expected)
  og=doc.xpath('//meta[@property="og:image"]/@content')
  check(len(og)==1 and (ROOT/og[0].removeprefix(ORIGIN+BASE)).is_file(),'og image')
  for e in doc.xpath('//*[@href or @src or @action]'):
   for attr in ['href','src','action']:
    value=e.get(attr)
    if not value:continue
    if value.startswith(BASE):
     links+=1;path=unquote(urlsplit(value).path[len(BASE):]);resolved=ROOT/path
     if resolved.is_dir():resolved=resolved/'index.html'
     check(resolved.exists(),f'broken {value}')
   if e.tag=='img':
    images+=1;check(bool(e.get('alt')),'image alt')
  for form in doc.xpath('//form[@data-rfq]'):
   forms+=1;names=[e.get('name') for e in form.xpath('.//*[@name]')]
   req={'company','name','country','email','phone','whatsapp','product','volume','requirements','attachment','consent','language','source'}
   check(req<=set(names),'missing fields')
   check(len(set(names))==len(names),'duplicate name')
   check(len(form.xpath('.//select[@name="product"]/option'))==18,'product options')
   if r=='suppliers':
    check(len(form.xpath('.//input[@name="location"][@required]'))==1,'supplier location')
    check(form.xpath('.//label[@for="country"]/text()')!=form.xpath('.//label[@for="location"]/text()'),'supplier country/location same label')
  if r.startswith('products/'):
   products+=1;k=r.split('/')[1]
   check(bool(doc.xpath('//a[contains(@href,"?product=")]')),'product RFQ')
   check(len(doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," specrow ")]'))==len(SPEC_INDEX[k]),'spec coverage')
   actual=doc.xpath('//img[@class="productimage"]/@src')
   check(actual==([BASE+'assets/img/'+PRODUCT_PHOTOS[k]+'.webp'] if k in PRODUCT_PHOTOS else []),'wrong product photo')
   check(len(doc.xpath('//*[@class="terms-grid"]/div'))==2,'Incoterms grouping')
   check(bool(doc.xpath('//*[@class="photo-note"]')),'photo disclaimer')
  for box in doc.xpath('//*[@class="mapbox"]'):
   maps+=1
   check(len(box.xpath('.//*[@class="land"]/@d'))==1 and len(box.xpath('.//*[@class="land"]/@d')[0])>10000,'geographic base layer')
   keys=box.xpath('.//button/@data-route');targets=box.xpath('.//*[@data-target]/@data-target')
   check(len(keys)==len(set(keys)) and set(keys)==set(targets),'map targets')
   check(all(len(x.split())==2 for x in box.xpath('.//polyline/@points')),'false route geometry')
  ids=doc.xpath('//*[@id]/@id');check(len(set(ids))==len(ids),'duplicate ID')
  check(all(x in ids for x in doc.xpath('//label[@for]/@for')),'label target')
sitemap=etree.parse(str(ROOT/'sitemap.xml'));locations=sitemap.xpath('//*[local-name()="loc"]/text()')
if set(locations)!=indexable or len(locations)!=len(indexable):errors.append('sitemap mismatch')
if len(set(descs))!=pages:errors.append('duplicate descriptions: '+str([k for k,v in Counter(descs).items() if v>1][:10]))
# Home and RFQ title may use identical localized wording only if actual title collision; report, do not hide.
if len(set(titles))!=pages:errors.append('duplicate titles: '+str([k for k,v in Counter(titles).items() if v>1][:10]))
print(json.dumps({'pages':pages,'indexed':len(indexable),'unique_descriptions':len(set(descs)),'unique_titles':len(set(titles)),'internal_link_checks':links,'image_tags':images,'forms':forms,'product_pages':products,'interactive_maps':maps,'errors':errors[:50],'error_count':len(errors)},ensure_ascii=False,indent=2))
assert not errors
