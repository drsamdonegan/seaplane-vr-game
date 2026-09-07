"""Retain the bounded rejected source studies without changing native content."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-limestone-source'


def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


assert not (OUT/'evidence.zip').exists(), 'Preserve completed source evidence'
protected=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/name)==value for name,value in protected.items())
native=read(ROOT/'docs/audits/2026-09-08-shadow-policy/preservation.json')
assert sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==native['map_sha256']
assert sha(ROOT/'unreal/SeaplaneVR/Config/DefaultEngine.ini')==native['config_sha256']
assert sha(ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend')=='ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a'
assert read(ROOT/'gates/limestone-source/exit.json')['process_absent']
assert read(ROOT/'scripts/game/limestone_surface.json')['stage']=='PARKED_SOURCE_3_OF_3'
files=list((ROOT/'gates/limestone-source').rglob('*'))
for folder in ['limestone-surface-v1','limestone-surface-v2','limestone-surface-v3','limestone-rock-source']:
    files+=list((ROOT/'artifacts/environment'/folder).rglob('*'))
for folder in ['limestone-source-review','limestone-source-review/daylight']:
    files+=list((ROOT/'artifacts/environment'/folder).glob('*.png'))
    files+=[ROOT/'artifacts/environment'/folder/'result.json']
for folder in ['coastal-cliff-source','limestone-rock-source']:
    provenance=ROOT/'artifacts/environment'/folder/'provenance.json'
    files.append(provenance)
    for row in read(provenance)['files'].values():
        path=provenance.parent/(row.get('file') or next(k for k,v in read(provenance)['files'].items() if v==row))
        assert sha(path)==row['sha256']
files += [ROOT/'scripts/game'/name for name in ['review_limestone_source.py','author_limestone_surface.py',
    'limestone_surface.json','refine_limestone_surface.py','limestone_surface_refine.json',
    'fracture_limestone_surface.py','limestone_surface_fracture.json','archive_limestone_source.py']]
for version in [1,2,3]:
    folder=ROOT/'artifacts/environment'/f'limestone-surface-v{version}'
    result=read(folder/'result.json')
    assert result['vertices']==140868 and result['triangles']==280200
    assert all(sha(folder/name)==value for name,value in result['files'].items())
for source,name in [('limestone-source-review/daylight/source-close.png','coastal-source.png'),
                    ('limestone-surface-v3/surface-wide.png','surface-wide.png'),
                    ('limestone-surface-v3/surface-close.png','surface-close.png')]:
    shutil.copyfile(ROOT/'artifacts/environment'/source,OUT/name)
files=sorted({p for p in files if p.is_file()})
items={p.relative_to(ROOT).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for path in files:archive.write(path,path.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as archive:
    for name,row in items.items():
        data=archive.read(name);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
(OUT/'index.json').write_text(json.dumps(dict(files=items,evidence_zip_sha256=sha(OUT/'evidence.zip'),
    preserved_map_sha256=native['map_sha256'],preserved_config_sha256=native['config_sha256'],
    unrelated_preserved=protected,source_study_result='PARKED_SOURCE_3_OF_3',native_visual_cycles=0),indent=2)+'\n')
print(json.dumps(dict(payloads=len(items),bytes=sum(x['bytes'] for x in items.values()))))
