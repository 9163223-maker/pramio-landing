"""Prove the live CMS metadata renderer has an identical clean-CMS baseline DOM."""
import os,sys,json,hashlib,re,urllib.request,urllib.error
from pathlib import Path
root=Path(__file__).resolve().parent.parent/'TK-Group'
base=os.environ.get('TK_QA_BASE','http://127.0.0.1:8765/TK-Group/')
if not re.fullmatch(r'http://(?:127\.0\.0\.1|localhost):\d+/TK-Group/',base):raise SystemExit('local QA only')
catalog=json.loads((root/'assets/catalog.json').read_text())
failed=[];results=[]
for lang in catalog['languages']:
 for route in catalog['pages']:
  path=root/lang/route/'index.html';url=base+lang+'/'+(route+'/' if route else '')
  expected=path.read_bytes()
  try:
   with urllib.request.urlopen(url,timeout=15) as response:
    actual=response.read()
    # render.php sets no-cache even with no CMS records; confirms rewrite ran.
    has_renderer=response.headers.get('Cache-Control')=='no-cache'
    headers={key:response.headers.get(key) for key in ('Content-Security-Policy','X-Content-Type-Options','Referrer-Policy','X-Frame-Options')}
    ok=response.status==200 and actual==expected and has_renderer and all(headers[key] for key in ('X-Content-Type-Options','Referrer-Policy','X-Frame-Options'))
    row={'lang':lang,'route':route,'pass':ok,'status':response.status,'rewrite':has_renderer,'sha256':hashlib.sha256(actual).hexdigest(),'headers':headers}
  except Exception as e:
   row={'lang':lang,'route':route,'pass':False,'error':str(e)}
  results.append(row)
  if not row['pass']:failed.append(row)
report={'packageManifestSha256':hashlib.sha256((root/'ops/manifest.json').read_bytes()).hexdigest(),'expected':420,'attempted':len(results),'pass':len(results)-len(failed),'fail':len(failed),'errors':failed,'results':results,'apache_headers':'BLOCKED actual Apache; PHP server does not apply .htaccess. CSP present in packaged .htaccess.'}
print(json.dumps(report,ensure_ascii=False,indent=2))
if failed or len(results)!=420:raise SystemExit(1)
