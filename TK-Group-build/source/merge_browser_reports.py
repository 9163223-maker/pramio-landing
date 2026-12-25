"""Validate complete matrix, not a sum of green shards. Run only after actual audits."""
import argparse,json,hashlib
from collections import Counter
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('directory',type=Path)
p.add_argument('--catalog',type=Path,default=Path('TK-Group/assets/catalog.json'))
args=p.parse_args()
catalog=json.loads(args.catalog.read_text())
manifest_bytes=(args.catalog.parent.parent/'ops/manifest.json').read_bytes()
expected_fingerprint=hashlib.sha256(manifest_bytes).hexdigest()
expected_release=json.loads(manifest_bytes)['release']
widths=(320,360,390,428,768,1024,1440,1920,2560)
languages=catalog['languages']; routes=catalog['pages']
assert len(languages)==7 and len(routes)==60 and len(set(routes))==60
expected={(engine,l,w,r,'portrait') for engine in ('chromium','webkit') for l in languages for w in widths for r in routes}
extra_expected={(engine,l,w,r,mode) for engine in ('chromium','webkit') for l in languages for w,mode in ((844,'landscape-mobile'),(720,'200%-desktop-zoom-equivalent')) for r in ('','products','logistics','rfq')}
controls_expected=set()
for engine in ('chromium','webkit'):
 for l in languages:
  for w in (320,360,390,428):
   for id in ('menu-open','menu-visible-actions','menu-escape','menu-language-mutual-exclusive','language-escape'):
    controls_expected.add((engine,l,w,'','portrait',id))
  for w in (390,1440):
   for r in ('','logistics','presence','markets'):
    for id in ('map-endpoint-mundra','map-endpoint-astara','map-endpoint-jakarta','map-keyboard'):
     controls_expected.add((engine,l,w,r,'portrait',id))
   for r, ids in {'products':('search-empty','search-reset','search-real-product'),'rfq':('prefill-product-market','incoterms-marine-only','required-form-validation','language-navigation'),'suppliers':('supplier-location',),'products/wheat-3':('language-navigation',),'logistics/hopper':('language-navigation',)}.items():
    for id in ids:controls_expected.add((engine,l,w,r,'portrait',id))
fingerprints=set()
cases={};extras={};controls={};dupes=[];failures=[];files=[]
def key(engine,item):return (engine,item['lang'],item['width'],item['route'],item['mode'])
for file in sorted(args.directory.rglob('matrix.json')):
    report=json.loads(file.read_text());files.append(str(file))
    if report.get('release')!=expected_release or report.get('engine') not in ('chromium','webkit'):
        failures.append(f'{file}: wrong release/engine');continue
    fingerprint=report.get('packageManifestSha256');fingerprints.add(fingerprint)
    if fingerprint!=expected_fingerprint:failures.append(f'{file}: package identity mismatch')
    if not report.get('browserVersion'):failures.append(f'{file}: no browser version')
    if report.get('limitations'):failures.append(f'{file}: {report["limitations"]}')
    if report.get('errors'):failures.append(f'{file}: {len(report["errors"])} recorded errors')
    engine=report['engine']
    for field,store in [('pages',cases),('extra',extras),('controls',controls)]:
        for item in report['results'][field]:
            k=key(engine,item)+(item['id'],) if field=='controls' else key(engine,item)
            if k in store:dupes.append(k)
            store[k]=item['pass'] is True
    for section in ('pages','extra','controls'):
        r=report[section]
        raw=report['results'][section]
        if r['attempted']!=len(raw) or r['pass']!=sum(bool(x['pass']) for x in raw):failures.append(f'{file}: inconsistent count {section}')
def summary(data,expect):
    return dict(expected=len(expect),attempted=len(set(data)&expect),pass_count=sum(data[k] for k in expect&set(data)),fail_count=sum(not data[k] for k in expect&set(data)),not_run=len(expect-set(data)),unexpected=len(set(data)-expect),missing_samples=sorted(expect-set(data))[:20])
# R009 UX tests run in the English shard of each engine, and exercise all seven locales.
ux={}
if expected_release=='R009':
    for file in sorted(args.directory.rglob('public-ux-test.json')):
        report=json.loads(file.read_text());engine=report.get('engine')
        rows=report.get('results',[])
        if engine in ux or engine not in ('chromium','webkit') or report.get('packageManifestSha256')!=expected_fingerprint or report.get('pass')!=10 or len(rows)!=10 or not all(r.get('pass') is True for r in rows):
            failures.append(f'{file}: invalid or duplicate R009 UX report')
        else:ux[engine]=10
    if set(ux)!= {'chromium','webkit'}:failures.append('Missing complete R009 public UX reports')
out={'public_ux':ux,'files':files,'matrix':summary(cases,expected),'extras':summary(extras,extra_expected),'controls':summary(controls,controls_expected),'expected_package_fingerprint':expected_fingerprint,'distinct_package_fingerprints':sorted(str(x) for x in fingerprints),'duplicates':dupes[:30],'failures':failures,'physical_iPhone':'BLOCKED: WebKit emulation is not a physical iPhone'}
print(json.dumps(out,ensure_ascii=False,indent=2))
if not files or len(fingerprints)!=1 or dupes or failures or any(out[area][status] for area in ('matrix','extras','controls') for status in ('fail_count','not_run','unexpected')):
    raise SystemExit(1)
