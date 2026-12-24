"""Rebuild R004 from the exact verified R001.1 ZIP plus tracked overlay."""
from pathlib import Path
import hashlib,json,zipfile,shutil,sys
from subprocess import run
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
ARCHIVE=BASE/'TK-GROUP-EXPORT-R001.1-UNZIP-PUBLIC_HTML.zip'
OUTPUT=BASE/'TK-GROUP-EXPORT-R004-FULL-UNZIP-PUBLIC_HTML.zip'
ROOT=BASE/'TK-Group'
def digest(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
if ARCHIVE.exists():
 if hashlib.sha1(b'blob '+str(ARCHIVE.stat().st_size).encode()+b'\0'+ARCHIVE.read_bytes()).hexdigest()!='cbedf6c4040c08d0b4c2ef74860d5d558ea99615':raise SystemExit('unexpected base archive')
 if ROOT.exists():raise SystemExit('clean disposable checkout required (TK-Group already exists)')
 with zipfile.ZipFile(ARCHIVE) as z:
  assert z.testzip() is None
  for n in z.namelist():
   p=Path(n);assert not p.is_absolute() and '..' not in p.parts and p.parts[0]=='TK-Group'
  z.extractall(BASE)
 shutil.copytree(BASE/'overlay',ROOT,dirs_exist_ok=True)
elif not ROOT.is_dir():raise SystemExit('base package missing')
run([sys.executable,str(HERE/'build.py')],check=True)
manifest={'release':'R004','status':'FULL_PACKAGE_HOST_PREFLIGHT_REQUIRED','base':'/TK-Group/','files':[]}
for p in sorted(ROOT.rglob('*')):
 if p.is_file() and p.name!='manifest.json':
  assert not p.is_symlink()
  manifest['files'].append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
(ROOT/'ops/manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
with zipfile.ZipFile(OUTPUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in sorted(ROOT.rglob('*')):
  if p.is_file():
   info=zipfile.ZipInfo(p.relative_to(BASE).as_posix(),date_time=(2026,12,24,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
   z.writestr(info,p.read_bytes(),compresslevel=9)
with zipfile.ZipFile(OUTPUT) as z:assert z.testzip() is None and len(z.namelist())==len(manifest['files'])+1 and all(n.startswith('TK-Group/') for n in z.namelist())
print(OUTPUT.name,OUTPUT.stat().st_size,digest(OUTPUT),len(manifest['files'])+1)
