"""Preserve the retired repository before user-authorized directory removal."""
from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT.parent/'Seaplanes'
DEST=ROOT/'artifacts/retired-repositories'
ARCHIVE=DEST/'Seaplanes-2026-09-10.zip'
assert SOURCE.is_dir() and not ARCHIVE.exists()
assert subprocess.check_output(['git','-C',str(SOURCE),'rev-parse','--show-toplevel'],text=True).strip().replace('\\','/')==SOURCE.as_posix()
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
files=[]
for p in SOURCE.rglob('*'):
    if p.is_file() and p.relative_to(SOURCE).parts[0]!='Library':
        assert not p.is_symlink() and not any(a.is_junction() for a in p.parents if a!=SOURCE.parent)
        files.append(p)
records={p.relative_to(SOURCE).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in files}
with zipfile.ZipFile(ARCHIVE,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(SOURCE).as_posix())
with zipfile.ZipFile(ARCHIVE) as z:
    assert z.testzip() is None and set(z.namelist())==set(records)
    for name,r in records.items():
        assert hashlib.sha256(z.read(name)).hexdigest()==r['sha256']
        assert sha(SOURCE/name)==r['sha256']
# Keep active planning local; retain the old look tooling/reference layout.
for source,dest in [(SOURCE/'docs/goals',ROOT/'docs/goals'),(SOURCE/'docs',ROOT/'legacy/Seaplanes/docs'),(SOURCE/'tools',ROOT/'legacy/Seaplanes/tools')]:
    assert not dest.exists();shutil.copytree(source,dest)
report=dict(source=str(SOURCE),archive=str(ARCHIVE.relative_to(ROOT)),archive_sha256=sha(ARCHIVE),archive_bytes=ARCHIVE.stat().st_size,
    excluded=['Library (regenerable Unity import cache)'],files=records,
    source_head=subprocess.check_output(['git','-C',str(SOURCE),'rev-parse','HEAD'],text=True).strip())
(DEST/'Seaplanes-2026-09-10.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(files=len(files),archive_bytes=report['archive_bytes'],archive_sha256=report['archive_sha256'])))
