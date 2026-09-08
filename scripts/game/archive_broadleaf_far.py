"""Retain the rejected far-canopy studies after restoring the saved production."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-crown-far'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
p=read(ROOT/'scripts/game/broadleaf_forest.json')
assert p['source_cycles_used']==2 and p['native_visual_cycles_used']==3 and p['impostor']['stage']=='ARCHIVED_REJECTED'
final=read(ROOT/'gates/mcp/crown-impostor-cleanup-1/result.json');assert final['result']=='IMPOSTOR_CLEANUP_PASS' and not final['dirty_after']
native=ROOT/'unreal/SeaplaneVR/Content'
packages={f.relative_to(native).as_posix():sha(f) for f in native.rglob('*') if f.suffix in ['.uasset','.umap']}
assert packages==final['packages']==read(ROOT/p['distance_policy']['saved_receipt'])['packages'] and len(packages)==1265
protected=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json');assert all(sha(ROOT/k)==v for k,v in protected.items())
source=ROOT/p['source_directory'];assert all(sha(source/k)==v for k,v in read(source/'manifest.json')['files'].items())
plugin=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Plugins/Experimental/ImpostorBaker')
assert all(sha(plugin/k)==v for k,v in read(ROOT/'gates/crown-impostor/plugin-files-before.json').items())
assert sha(ROOT/'unreal/SeaplaneVR/Config/DefaultEngine.ini')=='6edc2cba849373e82f5c195aee5755ffccfd054e3a2672cf5846d29c74e4b69f'
files=[]
for folder in ['gates/crown-far-source','gates/crown-impostor','artifacts/environment/coastal-crown-far-v1']:
    files+=list((ROOT/folder).rglob('*'))
for folder in (ROOT/'gates/mcp').glob('crown-impostor-*'):files+=list(folder.rglob('*'))
for name in ['author_broadleaf_far.py','broadleaf_impostor.py','broadleaf_impostor_trial.py','broadleaf_trial.py','broadleaf_forest.json','archive_broadleaf_far.py']:
    files.append(ROOT/'scripts/game'/name)
files+=[ROOT/'unreal/SeaplaneVR/BuildScripts/Start-UnrealMcp.ps1',ROOT/'gates/mcp/crown-policy-fresh-finish-1/world-after.json.gz',source/'manifest.json']
files=sorted({f for f in files if f.is_file()});items={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
OUT.mkdir(exist_ok=True);assert not (OUT/'evidence.zip').exists()
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in items.items():
        b=z.read(name);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
for source,target in [('artifacts/environment/coastal-crown-far-v1/far-overhead.png','rejected-cards.png'),('gates/crown-impostor/before/far-overhead.png','saved-overhead.png'),('gates/crown-impostor/candidate-3/far-overhead.png','rejected-impostor.png')]:shutil.copyfile(ROOT/source,OUT/target)
index=dict(result='FAR_CANOPY_REJECTED_PRODUCTION_RESTORED',source_cycles=2,native_visual_cycles=3,files=items,payloads=len(items),bytes=sum(v['bytes'] for v in items.values()),evidence_zip_sha256=sha(OUT/'evidence.zip'),actors=336,packages=1265,map_sha256=packages['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],unrelated_preserved=protected)
(OUT/'index.json').write_text(json.dumps(index,indent=2)+'\n');print(json.dumps({k:v for k,v in index.items() if k not in ['files','unrelated_preserved']}))
