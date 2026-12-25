#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"; trap 'kill "${server:-}" "${static:-}" 2>/dev/null || true; rm -rf "$tmp"' EXIT
mkdir "$tmp/web" "$tmp/private"; cp -a TK-Group "$tmp/web/"
export TK_PRIVATE_DIR="$tmp/private" TK_INITIAL_PASSWORD='CI-cms-render-password-888'
php "$tmp/web/TK-Group/ops/create-admin.php" cmsqa; unset TK_INITIAL_PASSWORD
php -S 127.0.0.1:8776 -t "$tmp/web" "$PWD/source/qa_router.php" >"$tmp/server.log" 2>&1 & server=$!
base=http://127.0.0.1:8776/TK-Group
for i in {1..30}; do curl -fsS "$base/" >/dev/null 2>&1 && break; sleep .2; done
python3 - "$tmp/web/TK-Group" "$base" <<'PY'
from pathlib import Path
import json,sys,urllib.request,re
root=Path(sys.argv[1]);base=sys.argv[2]
cat=json.loads((root/'assets/catalog.json').read_text());count=0
for lang in cat['languages']:
 for page in cat['pages']:
  route=f'{lang}/{page}/' if page else f'{lang}/'
  expected=(root/lang/page/'index.html').read_bytes()
  live=urllib.request.urlopen(base+'/'+route).read()
  assert expected==live,(lang,page,'byte difference on empty CMS')
  for field in ('title','description','document'):
   assert expected.count(f'data-cms-field="{field}"'.encode())==1,(lang,page,field)
  if page.startswith('products/'):
   assert expected.count(b'data-cms-field="photo"')==1,(lang,page,'photo')
   specs=re.findall(rb'data-cms-field="spec_(\d+)"',expected)
   assert specs and list(map(int,specs))==list(range(len(specs))),(lang,page,'spec slots')
  if page.startswith(('markets/','logistics/')):
   assert expected.count(b'data-cms-field="route_note"')==1,(lang,page,'route')
  count+=1
assert urllib.request.urlopen(base+'/').read()==(root/'index.html').read_bytes()
assert urllib.request.urlopen(base+'/index.html').read()==(root/'index.html').read_bytes()
print(f'Empty CMS PHP byte-exact PASS {count} localized pages + 2 root URLs; unique explicit slots verified')
PY
admin=$(curl -fsS -c "$tmp/cookies" "$base/admin.php")
token(){ printf '%s' "$1" | sed -n 's/.*name="csrf" value="\([a-f0-9]*\)".*/\1/p' | head -1; }
csrf=$(token "$admin")
curl -fsS -b "$tmp/cookies" -c "$tmp/cookies" -d "action=login&csrf=$csrf&username=cmsqa&password=CI-cms-render-password-888" "$base/admin.php" -o /dev/null
csrf=$(token "$(curl -fsS -b "$tmp/cookies" "$base/admin.php?view=content")")
test -n "$csrf"
status(){ curl -sS -o /dev/null -w '%{http_code}' "$@"; }
save(){ local p=$1 f=$2 v=$3 l=${4:-en}; test "$(status -b "$tmp/cookies" --data-urlencode action=content --data-urlencode "csrf=$csrf" --data-urlencode "language=$l" --data-urlencode "page=$p" --data-urlencode "field=$f" --data-urlencode "value=$v" "$base/admin.php")" = 303; }
reset(){ local p=$1 f=$2; test "$(status -b "$tmp/cookies" --data-urlencode action=content --data-urlencode "csrf=$csrf" --data-urlencode language=en --data-urlencode "page=$p" --data-urlencode "field=$f" -d reset=1 "$base/admin.php")" = 303; }
product=products/wheat-3
save "$product" title 'QA H1 <script>alert(1)</script>'
save "$product" description 'QA lead & "quote"'
save "$product" spec_0 'QA spec <b>data</b>'
save "$product" seo_title 'QA SEO <script>alert(2)</script>'
save "$product" seo_description 'QA description & "quote"'
save "$product" photo_alt 'QA ALT "quoted"'
test "$(status -b "$tmp/cookies" -d "action=content&csrf=$csrf&language=en&page=$product&field=spec_13&value=invalid" "$base/admin.php")" = 422
curl -fsS "$base/en/$product/" > "$tmp/alt.html"
grep -q 'alt="QA ALT &quot;quoted&quot;"' "$tmp/alt.html"
python3 - "$tmp/alt.html" <<'PY'
import re,sys
s=open(sys.argv[1]).read();tag=re.search(r'<img[^>]*data-cms-field="photo"[^>]*>',s).group()
assert 'srcset=' in tag and '/media.php?' not in tag
PY
python3 - "$tmp" <<'PY'
import sys,zlib,struct
from pathlib import Path
d=Path(sys.argv[1])
chunk=lambda t,p:struct.pack('>I',len(p))+t+p+struct.pack('>I',zlib.crc32(t+p)&0xffffffff)
(d/'good.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',100,100,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0\xaa\0'*100)*100))+chunk(b'IEND',b''))
b=b'%PDF-1.4\n';offset=[]
for i,o in enumerate([b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 100] >>'],1):
 offset.append(len(b));b+=f'{i} 0 obj\n'.encode()+o+b'\nendobj\n'
xref=len(b);b+=b'xref\n0 4\n0000000000 65535 f \n'+b''.join(f'{i:010d} 00000 n \n'.encode() for i in offset)+f'trailer\n<< /Root 1 0 R /Size 4 >>\nstartxref\n{xref}\n%%EOF\n'.encode()
(d/'good.pdf').write_bytes(b)
PY
upload(){ local p=$1 f=$2 asset=$3; test "$(status -b "$tmp/cookies" -F action=content -F "csrf=$csrf" -F language=en -F "page=$p" -F "field=$f" -F "asset=@$asset" "$base/admin.php")" = 303; }
upload "$product" photo "$tmp/good.png"
upload "$product" document "$tmp/good.pdf"
save "$product" document_label 'QA PDF & details'
save 'markets/india' route_note 'QA route <em>indicative</em>'
upload 'about' document "$tmp/good.pdf"
save '' title 'QA English home' en
save '' title 'QA Russian home' ru
curl -fsS "$base/en/$product/" > "$tmp/product.html"
curl -fsS "$base/en/markets/india/" > "$tmp/route.html"
curl -fsS "$base/en/about/" > "$tmp/about.html"
curl -fsS "$base/" > "$tmp/home.html"
curl -fsS "$base/en/" > "$tmp/en-home.html"
curl -fsS "$base/ru/" > "$tmp/ru-home.html"
curl -fsS "$base/content.php?lang=en&page=$product" > "$tmp/patches.json"
python3 - "$tmp" <<'PY'
import sys,re,json
from pathlib import Path
d=Path(sys.argv[1]);s=(d/'product.html').read_text();route=(d/'route.html').read_text();about=(d/'about.html').read_text()
assert 'data-cms-rendered="1"' in s
assert '<h1 data-cms-field="title">QA H1 &lt;script&gt;alert(1)&lt;/script&gt;</h1>' in s
assert '<p data-cms-field="description">QA lead &amp; &quot;quote&quot;</p>' in s
assert '<span data-cms-field="spec_0">QA spec &lt;b&gt;data&lt;/b&gt;</span>' in s
assert '<title>QA SEO &lt;script&gt;alert(2)&lt;/script&gt;</title>' in s
assert '<meta property="og:title" content="QA SEO &lt;script&gt;alert(2)&lt;/script&gt;">' in s
assert '<meta name="description" content="QA description &amp; &quot;quote&quot;">' in s
tag=re.search(r'<img[^>]*data-cms-field="photo"[^>]*>',s).group()
photo=re.search(r'src="(/TK-Group/media.php\?id=[a-f0-9]{40})"',tag).group(1)
assert 'srcset=' not in tag and 'sizes=' not in tag and 'alt="QA ALT &quot;quoted&quot;"' in tag
doc=re.search(r'<p data-cms-document data-cms-field="document"><a class="button" href="(/TK-Group/media.php\?id=[a-f0-9]{40})">QA PDF &amp; details</a></p>',s).group(1)
assert '<p data-cms-route-note data-cms-field="route_note">QA route &lt;em&gt;indicative&lt;/em&gt;</p>' in route
assert re.search(r'<p data-cms-document data-cms-field="document"><a class="button" href="/TK-Group/media.php\?id=[a-f0-9]{40}">[^<]+\(PDF\)</a></p>',about)
for p in ['home','ru-home']:
    assert '<h1 data-cms-field="title">QA Russian home</h1>' in (d/(p+'.html')).read_text(),p
    assert 'QA English home' not in (d/(p+'.html')).read_text(),p
assert '<h1 data-cms-field="title">QA English home</h1>' in (d/'en-home.html').read_text()
assert 'QA Russian home' not in (d/'en-home.html').read_text()
patches={p['slot']:p for p in json.loads((d/'patches.json').read_text())['patches']}
assert patches['photo']['src']==photo and patches['photo']['alt']=='QA ALT "quoted"' and patches['document']['href']==doc
assert patches['title']['text']=='QA H1 <script>alert(1)</script>'
(d/'photo-url').write_text(photo);(d/'doc-url').write_text(doc)
assert '<script>alert(1)</script>' not in s and '<script>alert(2)</script>' not in s
PY
photo=$(cat "$tmp/photo-url"); doc=$(cat "$tmp/doc-url")
curl -fsS "http://127.0.0.1:8776$photo" > "$tmp/read.png"; cmp "$tmp/good.png" "$tmp/read.png"
curl -fsS "http://127.0.0.1:8776$doc" > "$tmp/read.pdf"; cmp "$tmp/good.pdf" "$tmp/read.pdf"
node source/test_cms_fallback.cjs "$tmp/patches.json"
if [[ "${TK_CMS_BROWSER:-0}" = 1 ]]; then
  php -S 127.0.0.1:8777 -t "$tmp/web" >"$tmp/static.log" 2>&1 & static=$!
  for i in {1..20}; do curl -fsS 'http://127.0.0.1:8777/TK-Group/' >/dev/null 2>&1 && break; sleep .2; done
  node source/test_cms_browser.cjs
fi
reset "$product" photo
reset "$product" document
test "$(status "http://127.0.0.1:8776$photo")" = 404
test "$(status "http://127.0.0.1:8776$doc")" = 404
# A corrupt/manual DB entry cannot bypass the exact internal media owner.
php -r '$db=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");$s=$db->prepare("INSERT INTO content(language,page,field,value,updated) VALUES(?,?,?,?,?)");$s->execute(["en","products/wheat-3","photo","https://example.invalid/image.png",gmdate("c")]);'
curl -fsS "$base/en/$product/" > "$tmp/reset.html"
! grep -q 'example.invalid/image.png' "$tmp/reset.html"
grep -q 'srcset=' "$tmp/reset.html"
echo 'CMS actual admin save/raw HTML/SEO/spec/alt/media/document/route/home, public readback, XSS escaping, reset/unpublished denial PASS'
