"""Create the deterministic full package from immutable R001.1 and overlay."""
from pathlib import Path, PurePosixPath
from subprocess import run
import hashlib
import json
import shutil
import stat
import sys
import zipfile
from release import RELEASE, DEFAULT_LOCALE

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ARCHIVE = BASE / 'TK-GROUP-EXPORT-R001.1-UNZIP-PUBLIC_HTML.zip'
OUTPUT = BASE / f'TK-GROUP-EXPORT-{RELEASE}-FULL-UNZIP-PUBLIC_HTML.zip'
ROOT = BASE / 'TK-Group'
BASE_BLOB = 'cbedf6c4040c08d0b4c2ef74860d5d558ea99615'
ALIAS_SOURCE = BASE / 'lowercase-alias'
ALIAS_PREFIX = 'tk-group/'
FORBIDDEN_SUFFIXES = {'.sqlite', '.sqlite-wal', '.sqlite-shm', '.sqlite-journal', '.sqlite3', '.sqlite3-wal', '.sqlite3-shm', '.sqlite3-journal', '.db', '.db-wal', '.db-shm', '.db-journal', '.sql', '.pem',
                      '.key', '.p12', '.pfx', '.bak', '.log', '.docx', '.zip'}
FORBIDDEN_NAMES = {'.env', '.secret', 'config.php', 'credentials.json', 'secrets.json', 'id_rsa',
                   'id_ed25519', 'password.txt', 'private', 'tkgroup_private', 'backups', 'uploads', 'node_modules',
                   '.git', '__pycache__', 'session', 'sessions'}

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def validate_path(p):
    if any(x.lower() in FORBIDDEN_NAMES or x.lower().startswith('.env.') for x in p.parts):
        raise RuntimeError(f'Forbidden state/secret path: {p}')
    if p.suffix.lower() in FORBIDDEN_SUFFIXES:
        raise RuntimeError(f'Forbidden database/archive/key path: {p}')

if not ARCHIVE.is_file():
    raise SystemExit('Immutable base ZIP missing')
if hashlib.sha1(b'blob ' + str(ARCHIVE.stat().st_size).encode() + b'\0' + ARCHIVE.read_bytes()).hexdigest() != BASE_BLOB:
    raise SystemExit('Unexpected base archive')
if ROOT.exists():
    raise SystemExit('Clean disposable build required (TK-Group already exists)')
with zipfile.ZipFile(ARCHIVE) as z:
    if z.testzip() is not None:
        raise RuntimeError('Base archive CRC failed')
    seen = set()
    for info in z.infolist():
        n = info.filename
        p = PurePosixPath(n)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0] != 'TK-Group' or '\\' in n:
            raise RuntimeError(f'Invalid input path: {n}')
        if n in seen or stat.S_ISLNK(info.external_attr >> 16):
            raise RuntimeError(f'Duplicate or symlink input: {n}')
        seen.add(n)
        validate_path(p)
    z.extractall(BASE)
for p in (BASE / 'overlay').rglob('*'):
    if p.is_symlink():
        raise RuntimeError(f'Overlay symlink not allowed: {p}')
shutil.copytree(BASE / 'overlay', ROOT, dirs_exist_ok=True)
# Derive public/admin release chrome and deployment guide from a single owner.
for rel,count in [('admin.php',2),('ops/README.md',1)]:
    template=ROOT/rel
    content=template.read_text()
    if content.count('__TK_RELEASE__')!=count:raise RuntimeError('Unexpected release template: '+rel)
    template.write_text(content.replace('__TK_RELEASE__',RELEASE))
for rel in ('assets/app.js','render.php'):
    template=ROOT/rel
    content=template.read_text()
    if content.count('__TK_DEFAULT_LOCALE__')!=1:raise RuntimeError('Unexpected default locale template: '+rel)
    template.write_text(content.replace('__TK_DEFAULT_LOCALE__',DEFAULT_LOCALE))
# R005 media audit: obsolete labelled small retail bottle and low-resolution
# category image have canonical replacements; do not ship either unused asset.
for retired in ('oil.webp','wheat.webp'):
    (ROOT / 'assets/img' / retired).unlink(missing_ok=True)
run([sys.executable, str(HERE / 'build.py')], check=True)
run([sys.executable, str(HERE / 'build_geoip.py')], check=True)

manifest = {'release': RELEASE, 'status': 'FULL_PACKAGE_HOST_PREFLIGHT_REQUIRED',
            'base': '/TK-Group/', 'base_git_blob': BASE_BLOB, 'files': []}
manifest_path = ROOT / 'ops/manifest.json'
aliases = []
for alias_name in ('.htaccess', 'index.php'):
    alias = ALIAS_SOURCE / alias_name
    if not alias.is_file() or alias.is_symlink():
        raise RuntimeError(f'Safe lowercase alias missing: {alias_name}')
    aliases.append({'path': ALIAS_PREFIX + alias_name, 'bytes': alias.stat().st_size, 'sha256': digest(alias)})
manifest['aliases'] = aliases
for p in sorted(ROOT.rglob('*')):
    if p.is_symlink():
        raise RuntimeError(f'Symlink not allowed: {p}')
    rel = p.relative_to(ROOT)
    validate_path(rel)
    if p.is_file() and p != manifest_path:
        manifest['files'].append({'path': rel.as_posix(), 'bytes': p.stat().st_size, 'sha256': digest(p)})
manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
with zipfile.ZipFile(OUTPUT, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(ROOT.rglob('*')):
        if p.is_file():
            info = zipfile.ZipInfo(p.relative_to(BASE).as_posix(), date_time=(2026, 12, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, p.read_bytes(), compresslevel=9)
    for entry in aliases:
        alias = ALIAS_SOURCE / Path(entry['path']).name
        info = zipfile.ZipInfo(entry['path'], date_time=(2026, 12, 24, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        z.writestr(info, alias.read_bytes(), compresslevel=9)
with zipfile.ZipFile(OUTPUT) as z:
    names = z.namelist()
    assert z.testzip() is None and len(names) == len(set(names)) == len(manifest['files']) + len(aliases) + 1
    assert all(n.startswith('TK-Group/') or n in {a['path'] for a in aliases} for n in names)
    for entry in manifest['files']:
        payload = z.read('TK-Group/' + entry['path'])
        assert len(payload) == entry['bytes'] and hashlib.sha256(payload).hexdigest() == entry['sha256']
    for entry in aliases:
        payload = z.read(entry['path'])
        assert len(payload) == entry['bytes'] and hashlib.sha256(payload).hexdigest() == entry['sha256']
print(OUTPUT.name, OUTPUT.stat().st_size, digest(OUTPUT), len(manifest['files']) + len(aliases) + 1)
