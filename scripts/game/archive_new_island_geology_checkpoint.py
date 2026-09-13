"""Archive this finite geology review's receipts and unaltered pixels; no scene edits."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[2]
EVIDENCE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-13-geology/evidence.zip'
if OUT.exists():raise RuntimeError('Preserve existing geology evidence archive')
files=[]
for base in ('art-native','native'):
    for directory in sorted((EVIDENCE/base).iterdir()):
        if directory.is_dir() and directory.name.startswith(('aaa03-geology','aaa03-surface2')):
            files.extend((p,base+'/'+directory.name+'/'+p.relative_to(directory).as_posix()) for p in directory.rglob('*') if p.is_file())
files.extend((p,'blender/'+p.name) for p in EVIDENCE.glob('aaa03-geology*') if p.is_file())
for revision in ('003','004'):
    folder=ROOT/f'artifacts/islands/island_02/massing-v{revision}'
    files.extend((p,'source/'+folder.name+'/'+p.name) for p in folder.iterdir() if p.suffix=='.png' or p.name in ('manifest.json','authoring-config.json'))
for directory in ('aaa03-geology4-editor-1','aaa03-geology4-fresh-editor-1'):
    files.append((ROOT/'gates/new-island'/directory/'editor.log','editor/'+directory+'.log'))
OUT.parent.mkdir(parents=True,exist_ok=True)
manifest=[]
with zipfile.ZipFile(OUT,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for path,name in sorted(files,key=lambda row:row[1]):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
        manifest.append(dict(path=name,bytes=len(data),sha256=digest));archive.writestr(name,data)
    archive.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(OUT) as archive:
    assert archive.testzip() is None
    for row in manifest:assert hashlib.sha256(archive.read(row['path'])).hexdigest()==row['sha256']
print(json.dumps(dict(result='ARCHIVE_VERIFIED',files=len(manifest),bytes=OUT.stat().st_size,
                      sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(),path=str(OUT))))
