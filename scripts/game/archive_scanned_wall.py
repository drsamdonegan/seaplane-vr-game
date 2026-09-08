"""Archive the three rejected scanned-wall source attempts; preserve native world."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-scanned-wall-source'
def sha(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert not (OUT/'evidence.zip').exists()
OUT.mkdir(exist_ok=True)
profile=read(ROOT/'scripts/game/coastal_wall.json');assert profile['stage']=='PARKED_SOURCE_3_OF_3'
protected=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/k)==v for k,v in protected.items())
native=read(ROOT/'docs/audits/2026-09-08-shadow-policy/preservation.json')
assert sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==native['map_sha256']
assert sha(ROOT/'unreal/SeaplaneVR/Config/DefaultEngine.ini')==native['config_sha256']
assert sha(ROOT/profile['backing_blend'])==profile['backing_sha256']
assert sha(ROOT/profile['source_blend'])==profile['source_sha256']
files=[]
for folder in ['coastal-wall','rock-face-selection','east-wall-rocks']:files+=list((ROOT/'gates'/folder).rglob('*'))
for folder in ['coastal-wall-v1','rock-face-review','rock-face-source','east-wall-rocks-v1','east-wall-rocks-v2']:files+=list((ROOT/'artifacts/environment'/folder).rglob('*'))
for name in ['author_coastal_wall.py','coastal_wall.json','review_rock_faces.py','author_rock_wall.py','archive_scanned_wall.py']:files.append(ROOT/'scripts/game'/name)
files.append(ROOT/'artifacts/environment/coastal-cliff-source/provenance.json')
for asset in ['rock_face_01','rock_face_02']:
    folder=ROOT/'artifacts/environment/rock-face-source'/asset
    assert all(sha(folder/k)==v['sha256'] for k,v in read(folder/'provenance.json')['files'].items())
for folder in ['coastal-wall-v1','east-wall-rocks-v1','east-wall-rocks-v2']:
    base=ROOT/'artifacts/environment'/folder
    assert all(sha(base/k)==v for k,v in read(base/'result.json')['files'].items())
files=sorted({p for p in files if p.is_file()})
items={p.relative_to(ROOT).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in items.items():
        data=z.read(name);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
for source,target in [('coastal-wall-v1/wall-pier.png','distorted-fit.png'),('east-wall-rocks-v2/assembly-pier.png','final-pier.png'),('east-wall-rocks-v2/assembly-wide.png','final-wide.png'),('rock-face-review/rock_face_01-front.png','qualified-rock-source.png')]:shutil.copyfile(ROOT/'artifacts/environment'/source,OUT/target)
value=dict(result='PARKED_SOURCE_3_OF_3',native_visual_cycles=0,payloads=len(items),bytes=sum(v['bytes'] for v in items.values()),files=items,evidence_zip_sha256=sha(OUT/'evidence.zip'),preserved_map_sha256=native['map_sha256'],preserved_config_sha256=native['config_sha256'],unrelated_preserved=protected)
(OUT/'index.json').write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps({k:value[k] for k in ['result','payloads','bytes','evidence_zip_sha256']}))
