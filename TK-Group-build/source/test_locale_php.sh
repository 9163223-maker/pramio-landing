#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
php source/test_geoip.php
tmp="$(mktemp -d)"
trap 'if [[ -n "${server:-}" ]]; then kill "$server" 2>/dev/null || true; fi; rm -rf "$tmp"' EXIT
mkdir "$tmp/web"; cp -a TK-Group "$tmp/web/"
# The package contains only canonical public data and this lowercase entry alias.
mkdir "$tmp/web/tk-group"; cp -a lowercase-alias/. "$tmp/web/tk-group/"
php -S 127.0.0.1:8772 -t "$tmp/web" >"$tmp/server.log" 2>&1 & server=$!
base=http://127.0.0.1:8772/TK-Group
for i in {1..30}; do curl -fsS "$base/" >"$tmp/root.html" 2>/dev/null && break; sleep .2; done
grep -q 'hreflang=' "$tmp/root.html"
curl -fsS -D "$tmp/headers" -H 'X-Forwarded-For: 2.16.20.0' -H 'CF-IPCountry: RU' -H 'GeoIP-Country-Code: RU' "$base/locale.php?country=RU&ip=2.16.20.0" >"$tmp/result.json"
php -r '$x=json_decode(file_get_contents($argv[1]),true);if($x!==["country"=>null,"locale"=>null,"source"=>"unavailable"])exit(1);' "$tmp/result.json"
grep -qi '^Cache-Control:.*no-store' "$tmp/headers"
test "$(curl -s -o /dev/null -w '%{http_code}' -d 'country=RU' "$base/locale.php")" = 405
test "$(curl -s -o /dev/null -w '%{http_code}' "$base/ops/geoip.php")" = 404
curl -sS -D "$tmp/alias-headers" -o /dev/null 'http://127.0.0.1:8772/tk-group/?product=wheat-3&market=IN'
grep -qi '^Location: /TK-Group/?product=wheat-3&market=IN' "$tmp/alias-headers"
kill "$server"; wait "$server" 2>/dev/null || true; server=''
# Explicit server module variable. HTTP headers cannot override it.
GEOIP_COUNTRY_CODE=IR php -S 127.0.0.1:8772 -t "$tmp/web" >"$tmp/server.log" 2>&1 & server=$!
for i in {1..30}; do curl -fsS "$base/locale.php" >"$tmp/trusted.json" 2>/dev/null && break; sleep .2; done
php -r '$x=json_decode(file_get_contents($argv[1]),true);if($x!==["country"=>"IR","locale"=>"fa","source"=>"server"])exit(1);' "$tmp/trusted.json"
echo 'Locale HTTP root, untrusted headers/query, no-store, method/access guard, lowercase query preservation, trusted server signal PASS'
