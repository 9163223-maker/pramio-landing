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
php -S 127.0.0.1:8769 -t "$tmp/web" >"$tmp/server.log" 2>&1 & server=$!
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
test "$(status "$base/ops/preflight.php")" = 404
test "$(status "$base/ops/backup.php")" = 404
export TK_MANAGER_EMAIL='manager@example.test' TK_FROM_EMAIL='sender@example.test'
php "$tmp/web/TK-Group/ops/preflight.php" > "$tmp/preflight.json"
php -r '$p=json_decode(file_get_contents($argv[1]),true);if(!$p["ok"])exit(1);' "$tmp/preflight.json"
backup=$(php "$tmp/web/TK-Group/ops/backup.php")
backup_dir="$TK_PRIVATE_DIR/backups/$backup"
php -r '$d=$argv[1];$p=json_decode(file_get_contents($d."/manifest.json"),true);foreach($p["sha256"] as $f=>$h){if(hash_file("sha256",$d."/".$f)!==$h)exit(1);}$db=new SQLite3($d."/tkgroup.sqlite",SQLITE3_OPEN_READONLY);if($db->querySingle("SELECT count(*) FROM requests")!=3||$db->querySingle("PRAGMA integrity_check")!=="ok"||count(glob($d."/uploads/*.pdf"))!==1)exit(1);' "$backup_dir"
echo 'Preflight and consistent SQLite/PDF backup PASS'
