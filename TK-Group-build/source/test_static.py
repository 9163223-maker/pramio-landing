from pathlib import Path
from urllib.parse import urlsplit,unquote,parse_qs
from lxml import html,etree
from collections import Counter
import json,re,os
from html import unescape
from content import *
from commercial import commercial,SPEC_IDS
from build import ROOT,ALL,BASE,ORIGIN,LOW_VALUE,PRODUCT_PHOTOS,SPEC_INDEX
assert set(PRODUCT_PHOTOS)==set(PRODS), 'missing category illustration'
credits=json.loads((ROOT/'assets/img/credits.json').read_text())
assert not (ROOT/'assets/img/oil.webp').exists() and not (ROOT/'assets/img/wheat.webp').exists(), 'retired misleading/low-resolution assets must not ship'
assert PRODUCT_PHOTOS['bottled-sunflower-oil']=='oil-5l-schematic', '5L must use neutral schematic, not unverified bottle'
assert all(v in credits and credits[v].get('license') and (ROOT/'assets/img'/f'{v}.webp').is_file() for v in PRODUCT_PHOTOS.values()), 'missing licensed visual'
baseline=os.environ.get('TK_QA_RELEASE')=='R004'
GLYPHS=re.compile(r'[\u2190-\u21ff\u23e9-\u23fa\u25a0-\u25ff\u2600-\u26ff\u2700-\u27bf\u2900-\u297f\u2b00-\u2bff\U0001f000-\U0001faff\ufe0f\u20e3]')
errors=[];links=0;pages=0;forms=0;products=0;maps=0;images=0;descs=[];titles=[];indexable=set();spec_count=Counter()
for lang in LANGS:
 for r in ALL:
  f=ROOT/lang/r/'index.html';pages+=1
  if not f.exists():errors.append(f'missing {f}');continue
  doc=html.parse(str(f));root=doc.getroot(); label=f'{lang}/{r}'
  def check(condition,msg):
   if not condition: errors.append(f'{label}: {msg}')
  check(root.get('lang')==lang and root.get('dir')==('rtl' if lang in ['fa','ar'] else 'ltr'),'lang/dir')
  check(len(doc.xpath('//h1'))==1,'h1')
  if not baseline:
   if (ROOT/'ops/manifest.json').exists() and json.loads((ROOT/'ops/manifest.json').read_text())['release'] in ('R006','R007','R008','R009'):
    check(len(doc.xpath('//footer//a[@href="https://db-ip.com/"]'))==1,'required DB-IP attribution')
    check(len(doc.xpath('//details[contains(concat(" ",normalize-space(@class)," ")," lang ")]//a[@data-lang]'))==7,'seven language choices')
   if (ROOT/'ops/manifest.json').exists() and json.loads((ROOT/'ops/manifest.json').read_text())['release'] in ('R007','R008','R009'):
    check(len(doc.xpath('//footer//h2[@class="footer-heading"]'))==3,'footer section heading hierarchy')
   previous=0
   for e in doc.xpath('//main//*[self::h1 or self::h2 or self::h3 or self::h4 or self::h5 or self::h6]'):
    level=int(e.tag[1]);check(level<=previous+1,f'heading skipped H{previous} to H{level}: {e.text_content()[:80]}');previous=level
   check(all(not GLYPHS.search(e.text_content()) for e in doc.xpath('//button|//summary|//a|//label|//option')),'decorative UI glyph')
   check(len(doc.xpath('//header//a[contains(concat(" ",normalize-space(@class)," ")," brand ")]//img[contains(@src,"brand-light.svg") or contains(@src,"brand-dark.svg")]'))==1,'canonical brand header SVG')
   check(len(doc.xpath('//footer//a[contains(concat(" ",normalize-space(@class)," ")," brand ")]//img[contains(@src,"brand-light.svg") or contains(@src,"brand-dark.svg")]'))==1,'canonical brand footer SVG')
   vp=doc.xpath('//meta[@name="viewport"]/@content')
   check(len(vp)==1 and 'width=device-width' in vp[0] and not re.search(r'user-scalable\s*=\s*(?:0|no)|maximum-scale\s*=\s*1(?:\.0)?(?:,|$)',vp[0],re.I),'viewport scales restricted')
   for script in doc.xpath('//script[@type="application/ld+json"]'):
    try:
     data=json.loads(script.text);check(data.get('@context') in ('https://schema.org','http://schema.org'),'schema context')
    except Exception as ex:check(False,f'invalid Schema.org JSON: {ex}')
   check(len(doc.xpath('//script[@type="application/ld+json"]'))>=1,'Schema.org missing')
   for prop in ('og:title','og:description','og:url','og:type'):
    check(len(doc.xpath(f'//meta[@property="{prop}"]/@content'))==1,f'{prop} missing')

  controls=doc.xpath('//*[@class="cardlink" or contains(concat(" ",normalize-space(@class)," ")," button ") or @class="mobile-toggle"]')
  check(not any(any(c in e.text_content() for c in '↗↖☰◎▾') for e in controls),'decorative Unicode arrow')
  expected=ORIGIN+BASE+lang+'/'+(r+'/' if r else '')
  check(doc.xpath('//link[@rel="canonical"]/@href')==[expected],'canonical')
  alt={e.get('hreflang'):e.get('href') for e in doc.xpath('//link[@rel="alternate"]')}
  check(alt=={**{a:ORIGIN+BASE+a+'/'+(r+'/' if r else '') for a in LANGS},'x-default':ORIGIN+BASE+('ru' if (ROOT/'ops/manifest.json').exists() and json.loads((ROOT/'ops/manifest.json').read_text())['release']=='R009' else 'en')+'/'+(r+'/' if r else '')},'hreflang targets')
  desc=doc.xpath('//meta[@name="description"]/@content')
  check(len(desc)==1 and bool(desc[0].strip()),'description missing')
  descs.extend(desc);page_titles=doc.xpath('//head/title/text()');check(len(page_titles)==1 and bool(page_titles[0].strip()),'document title');titles.extend(page_titles)
  if not baseline:check(doc.xpath('//meta[@property="og:title"]/@content')==page_titles,'document and Open Graph title consistency')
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
    if not baseline:
     check(e.get('width','').isdigit() and int(e.get('width','0'))>0 and e.get('height','').isdigit() and int(e.get('height','0'))>0,'image lacks dimensions: '+str(e.get('src')))
     if e.get('src','').endswith('.webp') and int(e.get('width','0'))>575:
      check(bool(e.get('srcset')),'image has no responsive source set: '+str(e.get('src')))
     for item in e.get('srcset','').split(','):
      if not item.strip():continue
      image_path=item.strip().split()[0];check(image_path.startswith(BASE) and (ROOT/unquote(urlsplit(image_path).path[len(BASE):])).is_file(),'missing responsive image: '+image_path)

  c=commercial(lang)
  check(len(doc.xpath('//form[@data-rfq]'))==(1 if r in ('rfq','buyers','suppliers') else 0),'central forms only')
  if r in ('about','contacts'):
   blocks=doc.xpath('//*[@class="company-identity"]')
   check(len(blocks)==1 and all(str(c.get(k,'ООО «ТК ГРУПП»')) in blocks[0].text_content() for k in ('company_tax_id','company_registration_id','company_registered_address','company_legal_name')),'legal identity facts')
   check(len(doc.xpath('//a[@href="'+c['company_registry_url']+'"]'))>=1,'registry link')
   check(len(doc.xpath('//a[@href="'+BASE+'assets/docs/company-profile-'+('ru' if lang=='ru' else 'en')+'.pdf"]'))>=1,'company PDF link')
  if r.startswith('markets/'):
   market=r.split('/')[1]
   quotes=[parse_qs(urlsplit(x).query) for x in doc.xpath('//a/@href') if urlsplit(x).path==BASE+lang+'/rfq/']
   check(bool(quotes) and all(q.get('market')==[market] and q.get('source')==[r] for q in quotes),'market quote slug/source')
   product_links=[(urlsplit(x).path.rstrip('/').split('/')[-1],parse_qs(urlsplit(x).query)) for x in doc.xpath('//a/@href') if urlsplit(x).path.startswith(BASE+lang+'/products/')]
   contextual=[(sku,q) for sku,q in product_links if q.get('market')==[market] and q.get('source')==[r]]
   check(set(sku for sku,q in contextual)==set(c['markets'][market]['products']),'curated market product context')
  for form in doc.xpath('//form[@data-rfq]'):
   forms+=1;names=[e.get('name') for e in form.xpath('.//*[@name]')]
   req={'company','name','country','email','phone','whatsapp','product','volume','requirements','attachment','consent','language','source'}
   check(req<=set(names),'missing fields')
   check(len(set(names))==len(names),'duplicate name')
   if r!='suppliers':
    check(form.xpath('.//input[@name="market_context"]/@value')==[''],'empty market context')
    details=form.xpath('.//details[@data-rfq-details]')
    check(len(details)==1 and details[0].get('open') is None,'optional details closed')
    if details:
     check(set(details[0].xpath('.//*[@name]/@name'))>={'transport','incoterms','attachment'},'optional details fields')
     check(not details[0].xpath('.//*[@required]'),'required fields collapsed')
    check(not form.xpath('.//*[@name="country" or @name="destination"][@value and @value!=""]'),'unfounded destination')
   check(len(form.xpath('.//select[@name="product"]/option'))==18,'product options')
   if r=='suppliers':
    check(len(form.xpath('.//input[@name="location"][@required]'))==1,'supplier location')
    check(form.xpath('.//label[@for="country"]/text()')!=form.xpath('.//label[@for="location"]/text()'),'supplier country/location same label')
  if r.startswith('products/'):
   products+=1;k=r.split('/')[1]
   check(bool(doc.xpath('//a[contains(@href,"?product=")]')),'product RFQ')
   if not baseline and (ROOT/'ops/manifest.json').exists() and json.loads((ROOT/'ops/manifest.json').read_text())['release'] in ('R006','R007','R008','R009'):
    from urllib.parse import urlsplit,parse_qs
    rfqs=[x for x in doc.xpath('//a/@href') if urlsplit(x).path==BASE+lang+'/rfq/']
    check(len(rfqs)>=4 and all(parse_qs(urlsplit(x).query).get('product')==[k] and parse_qs(urlsplit(x).query).get('source')==[r] for x in rfqs),'every product quote action retains SKU/source')
   rows=doc.xpath('//*[@data-spec-id]')
   expected_specs=c['product_specs'][k]
   spec_count[lang]+=len(rows)
   check([x.get('data-spec-id') for x in rows]==[x['id'] for x in expected_specs],'exact localized specification IDs/order')
   for row,item in zip(rows,expected_specs):
    check(row.xpath('./span[1]/text()')==[item['label']] and row.xpath('./span[1]/small/text()')==([item['unit']] if item.get('unit') else []) and row.xpath('./span[2]/text()')==[item.get('target') or c['spec_pending']],'specification label/unit/target '+item['id'])
   check(set(SPEC_IDS[i] for i in SPEC_INDEX[k])<={x.get('data-spec-id') for x in rows},'base spec coverage')
   actual=doc.xpath('//img[@class="productimage"]/@src')
   check(actual==([BASE+'assets/img/'+PRODUCT_PHOTOS[k]+'.webp'] if k in PRODUCT_PHOTOS else []),'wrong product photo')
   check(len(doc.xpath('//*[@class="terms-grid"]/div'))==2,'Incoterms grouping')
   check(bool(doc.xpath('//*[@class="photo-note"]')),'photo disclaimer')
  export_maps=doc.xpath('//*[@data-export-map]')
  map_js=doc.xpath('//script[contains(@src,"export-map.js")]')
  map_css=doc.xpath('//link[contains(@href,"export-map.css")]')
  if (ROOT/'ops/manifest.json').exists() and json.loads((ROOT/'ops/manifest.json').read_text())['release'] in ('R008','R009'):
   check((ROOT/'assets/export-map.js').is_file() and (ROOT/'assets/export-map.css').is_file(),'export map assets exist')
   has_map=r in ('','logistics','presence','markets')
   check(len(export_maps)==len(map_js)==len(map_css)==int(has_map),'map assets scoped to geography pages')
   if has_map:
    b=export_maps[0]
    check(set(b.xpath('.//*[@data-map-filter]/@data-map-filter'))=={'all','ports','land','markets'},'map filter categories')
    groups={g:set(b.xpath('.//*[@data-map-route and @data-map-group="'+g+'"]/@data-map-route')) for g in ('ports','land','markets')}
    check(groups=={'ports':{'saint-petersburg','novorossiysk','vladivostok'},'land':{'astara','galaba','saryagash','samur'},'markets':{'mundra','jebel-ali','jakarta','colombo','chattogram','vietnam'}},'geography point categories')
    check(sorted(b.xpath('.//canvas[@aria-hidden="true" and @hidden]/@class'))==['export-map-gl','export-map-gpu'] and len(b.xpath('.//canvas'))==2,'progressive SVG fallback')
    check(not b.xpath('.//*[@data-map-route and @hidden]'),'map controls visible without WebGL/JS')
  for box in doc.xpath('//*[@class="mapbox"]'):
   maps+=1
   check(len(box.xpath('.//*[@class="land"]/@d'))==1 and len(box.xpath('.//*[@class="land"]/@d')[0])>10000,'geographic base layer')
   keys=box.xpath('.//button/@data-route');targets=box.xpath('.//*[@data-target]/@data-target') if baseline else box.xpath('.//*[@data-map-route]/@data-map-route')
   check(len(keys)==len(set(keys)) and set(keys)==set(targets),'map targets')
   if baseline:
    check(all(len(x.split())==2 for x in box.xpath('.//polyline/@points')),'false route geometry')
   else:
    check(not box.xpath('.//*[local-name()="polyline" or (local-name()="path" and contains(concat(" ",normalize-space(@class)," ")," route "))]'),'invented route geometry')
    check(all((line.get('x1')==line.get('x2') or line.get('y1')==line.get('y2')) and line.get('stroke-dasharray') for line in box.xpath('.//*[local-name()="line"]')),'non-graticule line')
    check(all(e.get('aria-label') and e.get('role')=='button' and e.get('tabindex')=='0' for e in box.xpath('.//*[@data-map-route]')),'map marker keyboard accessibility')

  ids=doc.xpath('//*[@id]/@id');check(len(set(ids))==len(ids),'duplicate ID')
  check(all(x in ids for x in doc.xpath('//label[@for]/@for')),'label target')
sitemap=etree.parse(str(ROOT/'sitemap.xml'));locations=sitemap.xpath('//*[local-name()="loc"]/text()')
if set(locations)!=indexable or len(locations)!=len(indexable):errors.append('sitemap mismatch')
if len(set(descs))!=pages:errors.append('duplicate descriptions: '+str([k for k,v in Counter(descs).items() if v>1][:10]))
# Home and RFQ title may use identical localized wording only if actual title collision; report, do not hide.
if len(set(titles))!=pages:errors.append('duplicate titles: '+str([k for k,v in Counter(titles).items() if v>1][:10]))
if not baseline:
 if forms!=21 or spec_count!=Counter({lang:99 for lang in LANGS}):errors.append('R007 forms/spec count '+str((forms,spec_count)))
 if (pages,len(ALL),len(LANGS),len(PRODS))!=(420,60,7,17): errors.append('page/catalog coverage count changed')
 for name in ('brand-light.svg','brand-dark.svg','favicon.svg'):
  candidates=list((ROOT/'assets').rglob(name))
  if len(candidates)!=1:errors.append('missing or duplicate identity asset: '+name);continue
  svg=etree.parse(str(candidates[0]));r=svg.getroot()
  if not r.get('viewBox') or svg.xpath('//*[local-name()="script" or local-name()="foreignObject"]'):errors.append('unsafe/invalid identity SVG: '+name)
  if any(v.startswith(('http:','https:','//')) for v in svg.xpath('//@*[local-name()="href"]')):errors.append('external resource in identity SVG: '+name)
 for file in [*Path(__file__).parent.glob('build.py'),*Path(__file__).parent.glob('content.py'),*Path(__file__).parent.glob('quality.py'),*Path(__file__).parent.glob('commercial.py'),*Path(__file__).parent.glob('rfq.py'),*Path(__file__).parent.glob('map_export.py'),*Path(__file__).parent.glob('catalog_ux.py'),*ROOT.rglob('*.php'),*(ROOT/'assets').rglob('*.js'),*(ROOT/'assets').rglob('*.css')]:
  txt=unescape(file.read_text())
  # JS/code point escapes and CSS pseudo-content escapes (not normal prose).
  txt=re.sub(r'\\u\{([0-9a-fA-F]{4,6})\}|\\u([0-9a-fA-F]{4})',lambda m:chr(int(m.group(1) or m.group(2),16)),txt)
  if file.suffix=='.css':
   txt=re.sub(r'\\([0-9a-fA-F]{4,6})(?:\s|(?=["\']))?',lambda m:chr(int(m.group(1),16)) if int(m.group(1),16)<=0x10FFFF else m[0],txt)
  found=GLYPHS.findall(txt)
  if found:errors.append(f'decorative Unicode in {file.relative_to(ROOT.parent)}: '+repr(sorted(set(found))))
if not baseline and (ROOT/'ops/manifest.json').exists():
 release=json.loads((ROOT/'ops/manifest.json').read_text())['release']
 if release=='R009':
  if (ROOT/'index.html').read_bytes()!=(ROOT/'ru/index.html').read_bytes():errors.append('Russian default root differs from Russian home')
  admin=(ROOT/'admin.php').read_text();ops=(ROOT/'ops/README.md').read_text()
  if f'assets/style.css?v={release}' not in admin or f'aria-label="Версия">{release}</span>' not in admin or '__TK_RELEASE__' in admin or f'# TK GROUP EXPORT — {release}' not in ops:errors.append('release/admin CSS key and deployment guide mismatch')
print(json.dumps({'pages':pages,'indexed':len(indexable),'unique_descriptions':len(set(descs)),'unique_titles':len(set(titles)),'internal_link_checks':links,'image_tags':images,'forms':forms,'product_pages':products,'specification_fields':dict(spec_count),'interactive_maps':maps,'errors':errors[:50],'error_count':len(errors)},ensure_ascii=False,indent=2))
assert not errors
