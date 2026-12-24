"""Compile the pinned DB-IP country CSV into deterministic fixed-width lookup data.

Run manually only when reviewing a new public DB-IP release. The build uses the
resulting pinned compressed chunks offline; it never fetches or records visitor IPs.
"""
import argparse
import csv
import gzip
import hashlib
import io
import ipaddress
import json
from pathlib import Path
import re

RELEASE = '2026-12'
SOURCE_URL = 'https://download.db-ip.com/free/dbip-country-lite-2026-12.csv.gz'
SOURCE_SHA1 = '54e57bdfda449e0be2dc91c3331e1a6aa6f5d7ac'  # published uncompressed CSV
SOURCE_COUNT = 711243
WIDTH = {4: 6, 6: 18}
CHUNK_BYTES = 240 * 1024
DATA = Path(__file__).resolve().parent / 'geoip-data'

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def compile_csv(source):
    raw = gzip.decompress(source)
    if hashlib.sha1(raw).hexdigest() != SOURCE_SHA1:
        raise ValueError('Official CSV release checksum mismatch')
    buffers = {4: bytearray(), 6: bytearray()}
    last = {4: -1, 6: -1}
    counts = {4: 0, 6: 0}
    last_country = {4: None, 6: None}
    rows = 0
    for start, end, country in csv.reader(io.TextIOWrapper(io.BytesIO(raw), encoding='ascii', newline='')):
        a, b = ipaddress.ip_address(start), ipaddress.ip_address(end)
        family = a.version
        if family != b.version or int(a) != last[family] + 1 or int(b) < int(a):
            raise ValueError('Range overlap/gap or wrong IP family')
        if not re.fullmatch('[A-Z]{2}', country):
            raise ValueError('Country format')
        # Contiguous equal-country ranges can be merged; coverage remains exact.
        if country != last_country[family]:
            buffers[family].extend(a.packed + country.encode('ascii'))
            counts[family] += 1
            last_country[family] = country
        last[family] = int(b)
        rows += 1
    if rows != SOURCE_COUNT or last != {4: (1<<32)-1, 6: (1<<128)-1}:
        raise ValueError('Unexpected count or incomplete address coverage')
    return raw, buffers, counts

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('csv_gz', type=Path)
    args = parser.parse_args()
    source = args.csv_gz.read_bytes()
    raw, buffers, counts = compile_csv(source)
    DATA.mkdir(parents=True, exist_ok=True)
    if any(DATA.iterdir()):
        raise SystemExit('Use a fresh empty geoip-data directory for a reviewed import')
    manifest = {'source': 'DB-IP IP to Country Lite', 'release': RELEASE, 'source_url': SOURCE_URL,
        'publisher_csv_sha1': SOURCE_SHA1, 'csv_sha256': sha256(raw), 'gzip_sha256': sha256(source),
        'source_rows': SOURCE_COUNT, 'licence': 'CC BY 4.0',
        'licence_url': 'https://creativecommons.org/licenses/by/4.0/',
        'attribution_url': 'https://db-ip.com/', 'transformation': 'Complete contiguous ranges: start (network byte order) + two ASCII country bytes; identical adjacent countries merged. No fabricated or inferred addresses.', 'families': {}}
    for family, data in buffers.items():
        assert len(data) == counts[family] * WIDTH[family]
        compressed = gzip.compress(data, compresslevel=9, mtime=0)
        chunks = []
        for i in range(0, len(compressed), CHUNK_BYTES):
            piece = compressed[i:i+CHUNK_BYTES]
            name = f'ipv{family}-{i//CHUNK_BYTES:03}.part'
            (DATA/name).write_bytes(piece)
            chunks.append({'path': name, 'bytes': len(piece), 'sha256': sha256(piece)})
        manifest['families'][str(family)] = {'file': f'ipv{family}.bin', 'records': counts[family],
            'record_bytes': WIDTH[family], 'bytes': len(data), 'sha256': sha256(data), 'chunks': chunks}
    (DATA/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2)+'\n')
    print(json.dumps({family:{'records': counts[family], 'bytes': len(buffers[family]), 'chunks':len(manifest['families'][str(family)]['chunks'])} for family in buffers}))
if __name__=='__main__':
    main()
