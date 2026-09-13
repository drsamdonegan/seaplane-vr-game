"""Archive finite local art receipts and exact pixels without changing any images/scenes."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[2]
EVIDENCE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-13-aaa-baseline/evidence.zip'
if OUT.exists():raise RuntimeError('Preserve existing checkpoint archive')
files=[]
for base in ('art-native','native'):
    for directory in sorted((EVIDENCE/base).iterdir()):
        if directory.is_dir() and (directory.name.startswith(('aaa01-','aaa02-','aaa03-')) or directory.name in ('island02-aaa-fresh-1','island02-aaa01-close-1')):
            files.extend(p for p in directory.rglob('*') if p.is_file())
files.extend(p for p in EVIDENCE.glob('aaa0*') if p.is_file())
files.extend([EVIDENCE/'jetty-tests-1/index.json',EVIDENCE/'jetty-editor-build-1.log'])
manifest=[]
with zipfile.ZipFile(OUT,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for path in sorted(set(files)):
        name=path.relative_to(EVIDENCE).as_posix()
        data=path.read_bytes()
        digest=hashlib.sha256(data).hexdigest()
        manifest.append(dict(path=name,bytes=len(data),sha256=digest))
        archive.writestr(name,data)
    # Preserve the diagnostic compile warning context separately from the source revisions.
    log=ROOT/'gates/new-island/aaa02-v2-native-editor-1/editor.log'
    log_data=log.read_bytes();log_name='editor/aaa02-v2-editor.log'
    archive.writestr(log_name,log_data)
    manifest.append(dict(path=log_name,bytes=len(log_data),sha256=hashlib.sha256(log_data).hexdigest()))
    archive.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(OUT) as archive:
    assert archive.testzip() is None
    for row in manifest:
        assert hashlib.sha256(archive.read(row['path'])).hexdigest()==row['sha256']
print(json.dumps(dict(result='ARCHIVE_VERIFIED',files=len(manifest),bytes=OUT.stat().st_size,
                      sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(),path=str(OUT))))
