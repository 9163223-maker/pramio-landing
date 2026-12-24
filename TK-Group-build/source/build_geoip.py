"""Materialize the pinned, licensed DB-IP binary data in one offline build."""
from pathlib import Path
import gzip, hashlib, json, re

HERE = Path(__file__).resolve().parent
DATA = HERE / 'geoip-data'
OUT = HERE.parent / 'TK-Group' / 'ops' / 'geoip'
MANIFEST = DATA / 'manifest.json'
EXPECTED_CSV_SHA1 = '54e57bdfda449e0be2dc91c3331e1a6aa6f5d7ac'

def digest(b):
    return hashlib.sha256(b).hexdigest()

def materialize():
    manifest = json.loads(MANIFEST.read_text())
    if manifest['release'] != '2026-12' or manifest['publisher_csv_sha1'] != EXPECTED_CSV_SHA1 or manifest['source_rows'] != 711243:
        raise ValueError('Unexpected GeoIP source release')
    if set(manifest['families']) != {'4','6'}:
        raise ValueError('GeoIP family manifest')
    if OUT.exists():
        raise ValueError('Clean GeoIP output required')
    OUT.mkdir(parents=True)
    for family in (4, 6):
        item = manifest['families'][str(family)]
        width = 6 if family == 4 else 18
        if item['file'] != f'ipv{family}.bin' or item['record_bytes'] != width:
            raise ValueError('GeoIP record format')
        chunks = []
        for i, chunk in enumerate(item['chunks']):
            name = f'ipv{family}-{i:03}.part'
            if chunk['path'] != name or not 0 < chunk['bytes'] <= 240*1024:
                raise ValueError('Unexpected GeoIP chunk name/size')
            raw = (DATA/name).read_bytes()
            if len(raw) != chunk['bytes'] or digest(raw) != chunk['sha256']:
                raise ValueError('GeoIP chunk integrity')
            chunks.append(raw)
        binary = gzip.decompress(b''.join(chunks))
        if len(binary) != item['bytes'] or len(binary) != item['records']*width or digest(binary) != item['sha256']:
            raise ValueError('GeoIP binary integrity')
        # Validate entire lookup order and country code syntax, not merely checksum.
        previous = None
        for offset in range(0,len(binary),width):
            packed = binary[offset:offset+width-2]
            country = binary[offset+width-2:offset+width]
            if (previous is None and any(packed)) or (previous is not None and packed <= previous) or not re.fullmatch(b'[A-Z]{2}',country):
                raise ValueError('GeoIP data ordering/format')
            previous = packed
        (OUT/item['file']).write_bytes(binary)
    # One canonical map feeds both server lookup and browser region fallback.
    mapping = json.loads((OUT.parent/'locale-map.json').read_text())
    if not isinstance(mapping,dict) or not mapping or any(not re.fullmatch(r'[A-Z]{2}',k) or v not in {'en','ru','fa','hi','id','vi','ar'} for k,v in mapping.items()):
        raise ValueError('Invalid canonical country-to-locale map')
    app = OUT.parent.parent/'assets'/'app.js'
    script = app.read_text()
    marker = 'const countryLocales=/*TK_COUNTRY_LOCALE_MAP*/{};'
    if script.count(marker)!=1:
        raise ValueError('Missing or duplicate canonical locale map marker')
    app.write_text(script.replace(marker,'const countryLocales='+json.dumps(mapping,ensure_ascii=True,separators=(',',':'),sort_keys=True)+';'))
    # Deploy only data + provenance, no duplicate source chunks.
    provenance = {k:v for k,v in manifest.items() if k!='families'}
    provenance['families'] = {k:{field:value for field,value in v.items() if field!='chunks'} for k,v in manifest['families'].items()}
    (OUT/'provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    print('GeoIP DB-IP 2026-12: verified IPv4+IPv6, source rows',manifest['source_rows'])

if __name__ == '__main__':
    materialize()
