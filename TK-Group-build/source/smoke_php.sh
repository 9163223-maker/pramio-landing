#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"; trap 'if [[ -n "${server:-}" ]]; then kill "$server" 2>/dev/null || true; fi; rm -rf "$tmp"' EXIT
mkdir "$tmp/web" "$tmp/private"
cp -a TK-Group "$tmp/web/"
export TK_PRIVATE_DIR="$tmp/private"
find "$tmp/web/TK-Group" -name '*.php' -print0 | xargs -0 -n1 php -l
export TK_INITIAL_PASSWORD='CI-only-test-password-888'
php "$tmp/web/TK-Group/ops/create-admin.php" ciadmin
unset TK_INITIAL_PASSWORD
# Emulate the exact localized-directory rewrite in .htaccess in the PHP test server.
cat > "$tmp/router.php" <<'PHP'
<?php
$path=parse_url($_SERVER['REQUEST_URI'],PHP_URL_PATH);
if(preg_match('~^/TK-Group/(en|ru|fa|hi|id|vi|ar)/(?:[a-z0-9-]+/)*(?:index\.html)?$~D',$path)){
  require $_SERVER['DOCUMENT_ROOT'].'/TK-Group/render.php';return true;
}
return false;
PHP
php -S 127.0.0.1:8769 -t "$tmp/web" "$tmp/router.php" >"$tmp/server.log" 2>&1 & server=$!
for i in {1..30}; do curl -fsS http://127.0.0.1:8769/TK-Group/en/ >/dev/null && break; sleep .2; done
base=http://127.0.0.1:8769/TK-Group
url=$base/api.php
buyer=(--data-urlencode 'kind=buyer' --data-urlencode 'language=en' --data-urlencode 'consent=1' --data-urlencode 'name=CI Test' --data-urlencode 'company=Test organisation' --data-urlencode 'country=India' --data-urlencode 'email=rfq@example.test' --data-urlencode 'product=wheat-3' --data-urlencode 'volume=70' --data-urlencode 'destination=Mundra')
supplier=(--data-urlencode 'kind=supplier' --data-urlencode 'language=ru' --data-urlencode 'consent=1' --data-urlencode 'name=CI Test' --data-urlencode 'company=Test supplier' --data-urlencode 'country=Russia' --data-urlencode 'location=Rostov' --data-urlencode 'email=supplier@example.test' --data-urlencode 'product=chickpeas' --data-urlencode 'volume=22')
rfq=$(curl -fsS "${buyer[@]}" "$url")
retry=$(curl -fsS "${buyer[@]}" "$url")
sup=$(curl -fsS "${supplier[@]}" "$url")
export RFQ="$rfq" RETRY="$retry" SUP="$sup"
php -r '$a=json_decode(getenv("RFQ"),true);$b=json_decode(getenv("RETRY"),true);$c=json_decode(getenv("SUP"),true);if(!$a["ok"]||!str_starts_with($a["reference"],"RFQ-")||!$b["duplicate"]||$a["reference"]!==$b["reference"]||!str_starts_with($c["reference"],"SUP-"))exit(1);'
status(){ curl -sS -o /dev/null -w '%{http_code}' "$@"; }
test "$(status -d 'kind=buyer&language=en' "$url")" = 422
test "$(status "${buyer[@]}" -d 'transport=hopper&incoterms=CIF' "$url")" = 422
test "$(status "${buyer[@]}" -d 'delivery_date=2027-02-30' "$url")" = 422
test "$(status "${buyer[@]}" -H 'Origin: https://example.invalid' "$url")" = 403
test "$(status "${buyer[@]}" -H 'Sec-Fetch-Site: cross-site' "$url")" = 403
test "$(status "$url")" = 405
test "$(status "$base/admin.php?export=1")" = 403
test "$(status "$base/admin.php?download=1")" = 403
test "$(status "$base/ops/bootstrap.php")" = 404
test "$(status "$base/ops/create-admin.php")" = 404
test "$(status "$base/ops/mail-worker.php")" = 404
php -r '$p=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");if($p->query("SELECT count(*) FROM requests")->fetchColumn()!=2||$p->query("SELECT count(*) FROM activity")->fetchColumn()!=2)exit(1);'
admin=$(curl -fsS -c "$tmp/cookies" "$base/admin.php")
csrf=$(printf '%s' "$admin" | sed -n 's/.*name="csrf" value="\([a-f0-9]*\)".*/\1/p' | head -1)
test -n "$csrf"
curl -fsS -b "$tmp/cookies" -c "$tmp/cookies" -d "action=login&csrf=$csrf&username=ciadmin&password=CI-only-test-password-888" "$base/admin.php" -o /dev/null
curl -fsS -b "$tmp/cookies" "$base/admin.php?export=1" > "$tmp/export.csv"
grep -q RFQ- "$tmp/export.csv"
grep -q SUP- "$tmp/export.csv"
# verify PDF validation with a spoof and a genuine minimal PDF with xref
python3 - "$tmp" <<'PY'
import sys
from pathlib import Path
d=Path(sys.argv[1]);(d/'fake.pdf').write_text('not a PDF')
b=b'%PDF-1.4\n'; offsets=[]
for i,obj in enumerate([b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 100] >>'],1):
 offsets.append(len(b));b+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
xref=len(b);b+=b'xref\n0 4\n0000000000 65535 f \n'+b''.join(f'{i:010d} 00000 n \n'.encode() for i in offsets)+f'trailer\n<< /Root 1 0 R /Size 4 >>\nstartxref\n{xref}\n%%EOF\n'.encode();(d/'good.pdf').write_bytes(b)
PY
multipart=(-F kind=buyer -F language=en -F consent=1 -F 'name=PDF Test' -F 'company=Test' -F country=India -F email=pdf@example.test -F product=whole-coriander -F volume=22 -F destination=Mundra)
test "$(status "${multipart[@]}" -F "attachment=@$tmp/fake.pdf;type=application/pdf" "$url")" = 422
test "$(status "${multipart[@]}" -F "attachment=@$tmp/good.pdf;type=application/pdf" "$url")" = 201
curl -fsS -b "$tmp/cookies" "$base/admin.php?download=3" > "$tmp/download.pdf"
cmp "$tmp/good.pdf" "$tmp/download.pdf"
echo 'PHP validation, RFQ/SUP, dedupe, origin, access, PDF and CSV checks PASS'
token(){ curl -fsS -b "$1" -c "$1" "$base/admin.php$2" | sed -n 's/.*name="csrf" value="\([a-f0-9]*\)".*/\1/p' | head -1; }
csrf=$(token "$tmp/cookies" '')
test -n "$csrf"
test "$(status -b "$tmp/cookies" -d 'action=status&csrf=bad&id=1&status=closed' "$base/admin.php")" = 403
test "$(status -b "$tmp/cookies" -d "action=status&csrf=$csrf&id=1&status=processing" "$base/admin.php")" = 303
curl -fsS -b "$tmp/cookies" "$base/admin.php?status=processing" > "$tmp/status.html"; grep -q 'В обработке' "$tmp/status.html"
test "$(status -b "$tmp/cookies" -d "action=newuser&csrf=$csrf&username=cieditor&password=CI-only-editor-password-888&role=editor" "$base/admin.php")" = 303
test "$(status -b "$tmp/cookies" -d "action=newuser&csrf=$csrf&username=cimanager&password=CI-only-manager-password-888&role=manager" "$base/admin.php")" = 303
login_role(){ local name=$1 pass=$2 jar=$3 t; touch "$jar"; t=$(token "$jar" ''); curl -fsS -b "$jar" -c "$jar" -d "action=login&csrf=$t&username=$name&password=$pass" "$base/admin.php" -o /dev/null; }
login_role cieditor CI-only-editor-password-888 "$tmp/editor"
login_role cimanager CI-only-manager-password-888 "$tmp/manager"
editor_csrf=$(token "$tmp/editor" '')
manager_csrf=$(token "$tmp/manager" '')
test "$(status -b "$tmp/editor" "$base/admin.php?export=1")" = 403
test "$(status -b "$tmp/editor" "$base/admin.php?download=3")" = 403
test "$(status -b "$tmp/editor" -d "action=status&csrf=$editor_csrf&id=1&status=closed" "$base/admin.php")" = 403
test "$(status -b "$tmp/manager" -d "action=content&csrf=$manager_csrf&language=en&page=products/wheat-3&field=title&value=unauthorized" "$base/admin.php")" = 403
test "$(status -b "$tmp/manager" -d "action=newuser&csrf=$manager_csrf&username=evil&password=CI-only-password-888&role=admin" "$base/admin.php")" = 403
test "$(status -b "$tmp/editor" -d "action=content&csrf=$editor_csrf&language=en&page=missing&field=title&value=test" "$base/admin.php")" = 422
# Exact CMS page and field; text is persisted as data, never interpreted as markup.
cms=(--data-urlencode action=content --data-urlencode "csrf=$editor_csrf" --data-urlencode language=en --data-urlencode page=products/wheat-3)
test "$(status -b "$tmp/editor" "${cms[@]}" --data-urlencode field=seo_title --data-urlencode 'value=QA <script>alert(1)</script>' "$base/admin.php")" = 303
curl -fsS "$base/en/products/wheat-3/" > "$tmp/rendered.html"
grep -q '<title>QA &lt;script&gt;alert(1)&lt;/script&gt;</title>' "$tmp/rendered.html"
! grep -q '<title>QA <script>' "$tmp/rendered.html"
curl -fsS -b "$tmp/editor" "$base/admin.php?view=content&language=en&page=products/wheat-3&field=seo_title" > "$tmp/cms.html"
grep -q 'QA &lt;script&gt;alert(1)&lt;/script&gt;' "$tmp/cms.html"
# Valid, real, 100x100 non-executable PNG; private PDF is not reused as public document.
python3 - "$tmp" <<'PYPNG'
import sys,zlib,struct
from pathlib import Path
chunk=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',100,100,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0\xaa\0'*100)*100))+chunk(b'IEND',b'')
(Path(sys.argv[1])/'good.png').write_bytes(data)
PYPNG
media=(-F action=content -F "csrf=$editor_csrf" -F language=en -F page=products/wheat-3)
test "$(status -b "$tmp/editor" "${media[@]}" -F field=photo -F "asset=@$tmp/good.pdf;type=image/png" "$base/admin.php")" = 422
test "$(status -b "$tmp/editor" "${media[@]}" -F field=photo -F "asset=@$tmp/good.png;type=image/png" "$base/admin.php")" = 303
test "$(status -b "$tmp/editor" "${media[@]}" -F field=document -F "asset=@$tmp/good.pdf;type=application/pdf" "$base/admin.php")" = 303
purl=$(php -r '$db=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");$q=$db->prepare("SELECT value FROM content WHERE field=?");$q->execute(["photo"]);echo $q->fetchColumn();')
durl=$(php -r '$db=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");$q=$db->prepare("SELECT value FROM content WHERE field=?");$q->execute(["document"]);echo $q->fetchColumn();')
curl -fsS "http://127.0.0.1:8769$purl" > "$tmp/public.png"; cmp "$tmp/public.png" "$tmp/good.png"
curl -fsS "http://127.0.0.1:8769$durl" > "$tmp/public.pdf"; cmp "$tmp/public.pdf" "$tmp/good.pdf"
curl -fsS "$base/content.php?lang=en&page=products/wheat-3" > "$tmp/cms.json"
php -r '$x=json_decode(file_get_contents($argv[1]),true);if(!$x["ok"]||$x["content"]["photo"]!==$argv[2]||$x["content"]["document"]!==$argv[3]||$x["content"]["seo_title"]!=="QA <script>alert(1)</script>")exit(1);' "$tmp/cms.json" "$purl" "$durl"
test "$(status "$base/content.php?lang=en&page=missing")" = 404
test "$(status "$base/content.php?lang=en&page=../ops")" = 400
test "$(status -b "$tmp/editor" "${cms[@]}" --data-urlencode field=photo --data-urlencode reset=1 "$base/admin.php")" = 303
test "$(status "http://127.0.0.1:8769$purl")" = 404
test "$(status -b "$tmp/editor" -d "action=logout&csrf=$editor_csrf" "$base/admin.php")" = 303
test "$(status -b "$tmp/editor" "${cms[@]}" --data-urlencode field=title --data-urlencode value=unauthorized "$base/admin.php")" = 403
echo 'CSRF, authenticated roles, filtering, CMS media isolation, escaped server SEO and logout PASS'

test "$(status "$base/ops/preflight.php")" = 404
test "$(status "$base/ops/backup.php")" = 404
export TK_MANAGER_EMAIL='manager@example.test' TK_FROM_EMAIL='sender@example.test'
php "$tmp/web/TK-Group/ops/preflight.php" > "$tmp/preflight.json"
php -r '$p=json_decode(file_get_contents($argv[1]),true);if(!$p["ok"])exit(1);' "$tmp/preflight.json"
backup=$(php "$tmp/web/TK-Group/ops/backup.php")
backup_dir="$TK_PRIVATE_DIR/backups/$backup"
php -r '$d=$argv[1];$p=json_decode(file_get_contents($d."/manifest.json"),true);foreach($p["sha256"] as $f=>$h){if(hash_file("sha256",$d."/".$f)!==$h)exit(1);}$db=new SQLite3($d."/tkgroup.sqlite",SQLITE3_OPEN_READONLY);if($db->querySingle("SELECT count(*) FROM requests")!=3||$db->querySingle("PRAGMA integrity_check")!=="ok"||count(glob($d."/uploads/*.pdf"))!==1)exit(1);' "$backup_dir"
echo 'Preflight and consistent SQLite/PDF backup PASS'

test "$(status "$base/ops/restore.php")" = 404
TK_RESTORE_DIR="$tmp/restored" php "$tmp/web/TK-Group/ops/restore.php" "$backup"
php -r '$d=$argv[1];$db=new SQLite3($d."/tkgroup.sqlite",SQLITE3_OPEN_READONLY);if($db->querySingle("SELECT count(*) FROM requests")!=3||$db->querySingle("SELECT count(*) FROM media")!=2||$db->querySingle("PRAGMA integrity_check")!=="ok"||count(glob($d."/uploads/*.pdf"))!==1||count(glob($d."/media/*"))!==2||$db->querySingle("SELECT count(*) FROM users")!=3)exit(1);' "$tmp/restored"
if TK_RESTORE_DIR="$TK_PRIVATE_DIR" php "$tmp/web/TK-Group/ops/restore.php" "$backup"; then exit 1; fi
echo 'Verified restore to a fresh private root; overwrite of live data denied PASS'

# Private path inside webroot must fail before creating a directory.
TK_PRIVATE_DIR="$tmp/web/forbidden-private" php -r '$_SERVER["DOCUMENT_ROOT"]=$argv[1];require $argv[2];try{tk_private();exit(1);}catch(RuntimeException $e){exit(0);}' "$tmp/web" "$tmp/web/TK-Group/ops/bootstrap.php"
test ! -e "$tmp/web/forbidden-private"
echo 'Private storage refusal before webroot creation PASS'

# PHP CLI can populate DOCUMENT_ROOT with an empty string. Never interpret
# that as cwd: cwd may be inside TK-Group, leaving siblings falsely private.
(
  cd "$tmp/web/TK-Group"
  TK_PRIVATE_DIR="$tmp/web/forbidden-cli" php -r 'unset($_SERVER["DOCUMENT_ROOT"]);require "ops/bootstrap.php";try{tk_private();exit(1);}catch(RuntimeException $e){exit(0);}'
)
test ! -e "$tmp/web/forbidden-cli"
echo 'CLI empty DOCUMENT_ROOT / public sibling refusal before creation PASS'
