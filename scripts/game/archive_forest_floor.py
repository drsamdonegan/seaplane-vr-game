"""Archive the saved floor study and verify its preserved production inputs."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-forest-floor'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
p=read(ROOT/'scripts/game/forest_floor.json');assert p['stage']=='SAVED' and p['native_visual_cycles_used']==2 and p['source_cycles_used']==2
final=read(ROOT/'gates/mcp/floor-fresh-close-1/result.json');saved=read(ROOT/'gates/mcp/floor-save-1/result.json');base=read(ROOT/p['baseline_receipt'])
assert final['result']=='FLOOR_CLOSE_PASS' and not final['dirty_after'] and final['packages']==saved['packages']
content=ROOT/'unreal/SeaplaneVR/Content';native={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.suffix in ['.uasset','.umap']}
assert native==final['packages'] and len(native)==1271
changed=[k for k,v in base['packages'].items() if native[k]!=v];assert changed==['SeaplaneVR/Maps/L_IslandJourney_V1.umap']
added=sorted(set(native)-set(base['packages']));assert len(added)==6 and all(k.startswith('SeaplaneVR/Environment/ForestFloor_V1/') for k in added)
protected=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json');assert all(sha(ROOT/k)==v for k,v in protected.items())
source_pins={'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend':'ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a','artifacts/environment/coastal-crown-v1/CoastalCrown.blend':'8bf55648b16716196eeed66fb7b0212b9443eb93523a464064ddeffc61da0e97','unreal/SeaplaneVR/Config/DefaultEngine.ini':'6edc2cba849373e82f5c195aee5755ffccfd054e3a2672cf5846d29c74e4b69f'}
assert all(sha(ROOT/k)==v for k,v in source_pins.items())
for folder in ['forest-floor-v1','forest-floor-v2']:
    source=ROOT/'artifacts/environment'/folder;assert all(sha(source/k)==v for k,v in read(source/'manifest.json')['files'].items())
files=[]
for folder in ['gates/floor-source','gates/floor-native','artifacts/environment/forest-floor-v1','artifacts/environment/forest-floor-v2','artifacts/environment/forest-floor-encoding-v1','artifacts/environment/forest-floor-source/forest_leaves_03']:
    files+=list((ROOT/folder).rglob('*'))
for folder in (ROOT/'gates/mcp').glob('floor-*'):files+=list(folder.rglob('*'))
for name in ['floor-cost-grove-1','floor-cost-plateau-1']:
    r=read(ROOT/'gates/mcp'/name/'result.json');assert r['result']=='FLOOR_COST_PASS' and not r['restore_errors']
    files+=[ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/row['file'] for row in r['stages']]
files+=list((ROOT/'scripts/game').glob('*forest_floor*'))
files+=[ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',ROOT/p['baseline_receipt'],ROOT/p['baseline_world'],ROOT/'gates/mcp/crown-policy-save-1/result.json',ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json']
files=sorted({f for f in files if f.is_file()});items={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
assert not (OUT/'evidence.zip').exists()
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in items.items():
        with z.open(name) as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
        assert z.getinfo(name).file_size==row['bytes'] and digest==row['sha256']
for source,name in [('gates/floor-native/before/crown-edge.png','before.png'),('gates/floor-native/fresh/crown-edge.png','saved-ground.png'),('gates/floor-native/fresh/aerial.png','saved-aerial.png')]:shutil.copyfile(ROOT/source,OUT/name)
index=dict(result='SAVED_FLOOR_FRESH_VERIFIED',source_cycles=2,native_visual_cycles=2,files=items,payloads=len(items),bytes=sum(v['bytes'] for v in items.values()),evidence_zip_sha256=sha(OUT/'evidence.zip'),actors=336,packages=1271,map_sha256=native['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],changed_previous=changed,added_native=added,unrelated_preserved=protected,source_and_config_preserved=source_pins)
(OUT/'index.json').write_text(json.dumps(index,indent=2)+'\n');print(json.dumps({k:v for k,v in index.items() if k not in ['files','unrelated_preserved','source_and_config_preserved']},indent=2))
