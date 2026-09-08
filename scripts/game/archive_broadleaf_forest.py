"""Archive licensed source, bounded native placement and restoration evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-08-broadleaf-forest'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert not (OUT/'evidence.zip').exists()
OUT.mkdir(exist_ok=True)
p=read(ROOT/'scripts/game/broadleaf_forest.json');assert p['stage']=='SAVED'
protected=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/k)==v for k,v in protected.items())
saved=read(ROOT/p['trial_saved_receipt']);fresh=read(ROOT/'gates/mcp/broadleaf-forest-fresh-1/result.json')
assert fresh['result']=='BROADLEAF_FOREST_AUDIT_PASS' and fresh['pid']!=saved['pid']
content=ROOT/'unreal/SeaplaneVR/Content';current={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.suffix in ['.uasset','.umap']}
assert current==saved['packages'] and len(current)==1265
old=read(ROOT/'gates/mcp/broadleaf-inspect-1/packages.json')
assert all(current[k]==v for k,v in old.items() if k!='SeaplaneVR/Maps/L_IslandJourney_V1.umap')
assert sha(ROOT/'unreal/SeaplaneVR/Config/DefaultEngine.ini')=='6edc2cba849373e82f5c195aee5755ffccfd054e3a2672cf5846d29c74e4b69f'
assert sha(ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend')=='ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a'
for name in ['tree_small_02','island_tree_02']:
    folder=ROOT/'artifacts/environment/forest-source'/name
    assert all(sha(folder/k)==v['sha256'] for k,v in read(folder/'provenance.json')['files'].items())
source=ROOT/p['source_directory'];assert all(sha(source/k)==v for k,v in read(source/'manifest.json')['files'].items())
files=[]
for folder in ['gates/forest-source','gates/forest-native','artifacts/environment/forest-source','artifacts/environment/forest-source-review','artifacts/environment/coastal-crown-v1']:
    files+=list((ROOT/folder).rglob('*'))
for folder in (ROOT/'gates/mcp').glob('broadleaf-*'):files+=list(folder.rglob('*'))
for folder in ['broadleaf_forest.json','review_forest_sources.py','author_broadleaf_forest.py','verify_broadleaf_exports.py','broadleaf_native.py','verify_broadleaf_native.py','broadleaf_trial.py','broadleaf_cost.py','archive_broadleaf_forest.py','analyze_broadleaf_cost.py']:
    files.append(ROOT/'scripts/game'/folder)
files+=list((ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('broadleaf-cost-*.csv'))
files=sorted({f for f in files if f.is_file() and f.suffix!='.blend1'})
items={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in items.items():
        data=z.read(name);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
for folder,name,target in [('baseline','crown-edge','before-ground'),('candidate-1','crown-edge','saved-ground'),('baseline','crown-overhead','before-overhead'),('candidate-1','crown-overhead','saved-overhead'),('fresh-1','crown-distance','fresh-distance')]:shutil.copyfile(ROOT/'gates/forest-native'/folder/(name+'.png'),OUT/(target+'.png'))
result=dict(result='SAVED_PARTIAL_1_OF_3',source_cycles=1,native_visual_cycles=1,actors=336,packages=1265,prior_nonmap_packages_preserved=1250,payloads=len(items),bytes=sum(v['bytes'] for v in items.values()),files=items,evidence_zip_sha256=sha(OUT/'evidence.zip'),map_sha256=current['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],unrelated_preserved=protected)
(OUT/'index.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['result','payloads','bytes','evidence_zip_sha256','map_sha256']}))
