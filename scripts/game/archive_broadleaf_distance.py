"""Archive the saved second-cycle native grove LOD policy and its evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/audits/2026-09-08-crown-distance'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
p=read(ROOT/'scripts/game/broadleaf_forest.json');d=p['distance_policy'];assert d['stage']=='SAVED' and p['native_visual_cycles_used']==2 and p['source_cycles_used']==1
saved=read(ROOT/d['saved_receipt']);fresh=read(ROOT/'gates/mcp/crown-policy-fresh-1/result.json');assert fresh['result']=='BROADLEAF_POLICY_AUDIT_PASS' and fresh['pid']!=saved['pid']
native=ROOT/'unreal/SeaplaneVR/Content';current={f.relative_to(native).as_posix():sha(f) for f in native.rglob('*') if f.suffix in ['.uasset','.umap']};assert current==saved['packages'] and len(current)==1265
prior=read(ROOT/p['trial_saved_receipt'])['packages'];assert all(current[k]==v for k,v in prior.items() if k!='SeaplaneVR/Maps/L_IslandJourney_V1.umap')
protected=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json');assert all(sha(ROOT/k)==v for k,v in protected.items())
assert sha(ROOT/'unreal/SeaplaneVR/Config/DefaultEngine.ini')=='6edc2cba849373e82f5c195aee5755ffccfd054e3a2672cf5846d29c74e4b69f'
source=ROOT/p['source_directory'];assert all(sha(source/k)==v for k,v in read(source/'manifest.json')['files'].items())
files=list((ROOT/'gates/crown-distance').rglob('*'))
for pattern in ['crown-distance-*','crown-policy-*']:
    for folder in (ROOT/'gates/mcp').glob(pattern):files+=list(folder.rglob('*'))
for name in ['broadleaf_distance.py','broadleaf_trial.py','broadleaf_forest.json','broadleaf_cost.py','pine_forest_motion.py','capture_broadleaf_motion.ps1','analyze_broadleaf_cost.py','archive_broadleaf_distance.py']:files.append(ROOT/'scripts/game'/name)
files+=list((ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('crown-policy-cost-*.csv'))
files+=[ROOT/'gates/forest-native/performance.json',ROOT/'gates/forest-native/views.json',ROOT/'gates/mcp/broadleaf-forest-save-1/result.json',ROOT/'gates/mcp/broadleaf-forest-save-1/world-after.json.gz',source/'manifest.json']
files=sorted({f for f in files if f.is_file()});items={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
OUT.mkdir(exist_ok=True);assert not (OUT/'evidence.zip').exists()
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in items.items():
        data=z.read(name);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
for folder,name,target in [('candidate-2','crown-overhead','saved-overhead'),('fresh','crown-edge','fresh-ground'),('fresh','crown-distance','fresh-distance')]:shutil.copyfile(ROOT/'gates/crown-distance'/folder/(name+'.png'),OUT/(target+'.png'))
value=dict(result='SAVED_BROADLEAF_POLICY_2_OF_3',source_cycles=1,native_visual_cycles=2,actors=336,packages=1265,unchanged_nonmap_packages=1264,files=items,payloads=len(items),bytes=sum(v['bytes'] for v in items.values()),evidence_zip_sha256=sha(OUT/'evidence.zip'),map_sha256=current['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],unrelated_preserved=protected)
(OUT/'index.json').write_text(json.dumps(value,indent=2)+'\n');print(json.dumps({k:value[k] for k in ['result','payloads','bytes','evidence_zip_sha256','map_sha256']}))
