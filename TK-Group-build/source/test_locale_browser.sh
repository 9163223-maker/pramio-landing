#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'kill "${server1:-}" "${server2:-}" 2>/dev/null || true; rm -rf "$tmp"' EXIT
mkdir "$tmp/web" "$tmp/private"
cp -a TK-Group "$tmp/web/"
export TK_PRIVATE_DIR="$tmp/private"
php -S 127.0.0.1:8773 -t "$tmp/web" >"$tmp/server1.log" 2>&1 & server1=$!
GEOIP_COUNTRY_CODE=IR php -S 127.0.0.1:8774 -t "$tmp/web" >"$tmp/server2.log" 2>&1 & server2=$!
for i in {1..30}; do curl -fsS 'http://127.0.0.1:8773/TK-Group/' >/dev/null 2>&1 && curl -fsS 'http://127.0.0.1:8774/TK-Group/' >/dev/null 2>&1 && break; sleep .2; done
node source/test_locale_browser.cjs
