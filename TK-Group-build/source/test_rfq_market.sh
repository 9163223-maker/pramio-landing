#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'if [[ -n "${server:-}" ]]; then kill "$server" 2>/dev/null || true; fi; rm -rf "$tmp"' EXIT
mkdir "$tmp/web" "$tmp/private"; cp -a TK-Group "$tmp/web/"
export TK_PRIVATE_DIR="$tmp/private" TK_INITIAL_PASSWORD='CI-market-audit-password-888'
php "$tmp/web/TK-Group/ops/create-admin.php" marketqa
unset TK_INITIAL_PASSWORD
php -S 127.0.0.1:8775 -t "$tmp/web" >"$tmp/server.log" 2>&1 & server=$!
base=http://127.0.0.1:8775/TK-Group; url="$base/api.php"
for i in {1..30}; do curl -fsS "$base/en/rfq/" > /dev/null 2>&1 && break; sleep .2; done
buyer=(--data-urlencode 'kind=buyer' --data-urlencode 'language=en' --data-urlencode 'consent=1' --data-urlencode 'name=Market QA' --data-urlencode 'company=QA company' --data-urlencode 'country=United Arab Emirates' --data-urlencode 'email=market@example.test' --data-urlencode 'product=wheat-3' --data-urlencode 'volume=70' --data-urlencode 'destination=Mundra' --data-urlencode 'source=products/wheat-3' --data-urlencode 'requirements=Contract specification only' --data-urlencode 'packaging=bag50' --data-urlencode 'transport=ship' --data-urlencode 'incoterms=CIF')
status(){ curl -sS -o "$tmp/status.json" -w '%{http_code}' "$@"; }
test "$(status "${buyer[@]}" "$url")" = 201; cp "$tmp/status.json" "$tmp/legacy.json"
test "$(status "${buyer[@]}" "$url")" = 200; cp "$tmp/status.json" "$tmp/legacy-duplicate.json"
test "$(status "${buyer[@]}" -d market_context=india "$url")" = 201; cp "$tmp/status.json" "$tmp/context.json"
test "$(status "${buyer[@]}" -d market_context=india "$url")" = 200; cp "$tmp/status.json" "$tmp/context-duplicate.json"
test "$(status "${buyer[@]}" -d market_context=unknown-market "$url")" = 422
grep -q '"code":"market_context"' "$tmp/status.json"
test "$(status "${buyer[@]}" -d market_context=../ops "$url")" = 422
test "$(status "${buyer[@]}" -d 'market_context=India' "$url")" = 422
test "$(status "${buyer[@]}" -d 'market_context=india&country=' "$url")" = 422
test "$(status "${buyer[@]}" -d 'market_context=india&destination=' "$url")" = 422
test "$(status "${buyer[@]}" -d 'market_context=india&email=' "$url")" = 422
test "$(status "${buyer[@]}" -d 'market_context=india&consent=0' "$url")" = 422
test "$(status "${buyer[@]}" -d 'market_context=india&kind=supplier&location=Rostov' "$url")" = 422
test "$(status "${buyer[@]}" -d 'market_context=india&transport=hopper&incoterms=CIF' "$url")" = 422
php -r '
$dir=$argv[1];$j=fn($f)=>json_decode(file_get_contents($dir."/".$f.".json"),true);
$old=$j("legacy");$oldDup=$j("legacy-duplicate");$new=$j("context");$newDup=$j("context-duplicate");
if(!$old["ok"]||!$new["ok"]||$old["reference"]===$new["reference"]||$oldDup["reference"]!==$old["reference"]||$newDup["reference"]!==$new["reference"]||!$oldDup["duplicate"]||!$newDup["duplicate"])exit(1);
$db=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");
$rows=$db->query("SELECT reference,source,payload FROM requests ORDER BY id")->fetchAll(PDO::FETCH_ASSOC);if(count($rows)!==2)exit(1);
$a=json_decode($rows[0]["payload"],true);$b=json_decode($rows[1]["payload"],true);
if(array_key_exists("market_context",$a)||$b["market_context"]!=="india"||$b["country"]!=="United Arab Emirates"||$b["destination"]!=="Mundra"||$b["product"]!=="wheat-3"||$b["volume"]!=="70"||$b["incoterms"]!=="CIF"||$b["transport"]!=="ship"||$rows[1]["source"]!=="products/wheat-3")exit(1);
' "$tmp"
admin=$(curl -fsS -c "$tmp/cookies" "$base/admin.php")
csrf=$(printf '%s' "$admin" | sed -n 's/.*name="csrf" value="\([a-f0-9]*\)".*/\1/p' | head -1)
curl -fsS -b "$tmp/cookies" -c "$tmp/cookies" -d "action=login&csrf=$csrf&username=marketqa&password=CI-market-audit-password-888" "$base/admin.php" -o /dev/null
curl -fsS -b "$tmp/cookies" "$base/admin.php?export=1" > "$tmp/export.csv"
curl -fsS -b "$tmp/cookies" "$base/admin.php?id=2" > "$tmp/detail.html"
grep -q 'Целевой рынок (интерес)' "$tmp/detail.html"; grep -q 'Индия' "$tmp/detail.html"
python3 - "$tmp/export.csv" <<'PY'
import csv,sys
with open(sys.argv[1],encoding='utf-8-sig') as f:
 rows=list(csv.reader(f))
 assert len(rows)==3 and rows[0][-1]=='market_context'
 assert rows[1][-1]=='india' and rows[2][-1]==''
 assert rows[1][rows[0].index('country')]=='United Arab Emirates' and rows[1][rows[0].index('destination')]=='Mundra'
PY
echo 'RFQ actual HTTP201, legacy and market idempotency, independent country/destination, strict market validation, required email/consent, SQLite readback, admin/CSV PASS'
