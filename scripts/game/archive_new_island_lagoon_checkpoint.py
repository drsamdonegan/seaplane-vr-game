"""Archive the finite AAA-04 shelf/material review with verified, unaltered evidence."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = Path('D:/SeaplaneVR-Authoring/new-island')
OUT = ROOT/'docs/audits/new-island/2026-09-13-lagoon/evidence.zip'
if OUT.exists():
    raise RuntimeError('Preserve existing lagoon evidence archive')
files = []
for base in ('art-native', 'native'):
    for directory in sorted((EVIDENCE/base).iterdir()):
        if directory.is_dir() and directory.name.startswith('aaa04-'):
            files.extend((p, base+'/'+directory.name+'/'+p.relative_to(directory).as_posix())
                         for p in directory.rglob('*') if p.is_file())
files.extend((p, 'blender/'+p.name) for p in EVIDENCE.glob('aaa04-*') if p.is_file())
folder = ROOT/'artifacts/islands/island_02/massing-v005'
for name in ('manifest.json', 'authoring-config.json', 'shelf-check.json'):
    files.append((folder/name, 'source/massing-v005/'+name))
for directory in sorted((ROOT/'gates/new-island').glob('aaa04-*')):
    log = directory/'editor.log'
    if log.exists():
        files.append((log, 'editor/'+directory.name+'.log'))
for path in sorted((EVIDENCE/'art-native/aaa05-canopy-inspect-1').glob('*.json')):
    files.append((path, 'next-stage/aaa05-canopy-inspect-1/'+path.name))
for name in ('new_island_art_native.py', 'new_island_lagoon_native.py', 'new_island_lagoon.json',
             'new_island_massing_geometry_v5.py', 'new_island_massing_v5.json',
             'verify_new_island_shelf_source.py', 'new_island_canopy_native.py'):
    files.append((ROOT/'scripts/game'/name, 'recipe/'+name))
OUT.parent.mkdir(parents=True, exist_ok=True)
manifest = []
with zipfile.ZipFile(OUT, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for path, name in sorted(files, key=lambda row: row[1]):
        data = path.read_bytes()
        manifest.append(dict(path=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()))
        archive.writestr(name, data)
    archive.writestr('manifest.json', json.dumps(manifest, indent=2)+'\n')
with zipfile.ZipFile(OUT) as archive:
    assert archive.testzip() is None
    for row in manifest:
        assert hashlib.sha256(archive.read(row['path'])).hexdigest() == row['sha256']
print(json.dumps(dict(result='ARCHIVE_VERIFIED', files=len(manifest), bytes=OUT.stat().st_size,
                      sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(), path=str(OUT))))
