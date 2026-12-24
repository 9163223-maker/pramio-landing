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
for i in {1..20}; do curl -fsS http://127.0.0.1:8769/TK-Group/en/ >/dev/null && break; sleep .2; done
url=http://127.0.0.1:8769/TK-Group/api.php
buyer=$(curl -fsS --data-urlencode 'kind=buyer' --data-urlencode 'language=en' --data-urlencode 'consent=1' --data-urlencode 'name=CI Test' --data-urlencode 'company=Test organisation' --data-urlencode 'country=India' --data-urlencode 'email=rfq@example.test' --data-urlencode 'product=wheat-3' --data-urlencode 'volume=70' --data-urlencode 'destination=Mundra' "$url")
supplier=$(curl -fsS --data-urlencode 'kind=supplier' --data-urlencode 'language=ru' --data-urlencode 'consent=1' --data-urlencode 'name=CI Test' --data-urlencode 'company=Test supplier' --data-urlencode 'country=Russia' --data-urlencode 'email=supplier@example.test' --data-urlencode 'product=chickpeas' --data-urlencode 'volume=22' "$url")
echo "$buyer" | php -r '$j=json_decode(stream_get_contents(STDIN),true);if(!$j["ok"]||!str_starts_with($j["reference"],"RFQ-"))exit(1);'
echo "$supplier" | php -r '$j=json_decode(stream_get_contents(STDIN),true);if(!$j["ok"]||!str_starts_with($j["reference"],"SUP-"))exit(1);'
invalid=$(curl -s -o /dev/null -w '%{http_code}' -d 'kind=buyer&language=en' "$url")
test "$invalid" = 422
php -r '$p=new PDO("sqlite:".getenv("TK_PRIVATE_DIR")."/tkgroup.sqlite");if($p->query("SELECT count(*) FROM requests")->fetchColumn()!=2)exit(1);'
admin=$(curl -fsS -c "$tmp/cookies" http://127.0.0.1:8769/TK-Group/admin.php)
csrf=$(printf '%s' "$admin" | sed -n 's/.*name="csrf" value="\([a-f0-9]*\)".*/\1/p' | head -1)
test -n "$csrf"
curl -fsS -b "$tmp/cookies" -c "$tmp/cookies" -d "action=login&csrf=$csrf&username=ciadmin&password=CI-only-test-password-888" http://127.0.0.1:8769/TK-Group/admin.php -o /dev/null
curl -fsS -b "$tmp/cookies" 'http://127.0.0.1:8769/TK-Group/admin.php?export=1' | grep -q RFQ-
echo 'PHP RFQ/SUPPLIER/admin/CSV smoke test PASS'
