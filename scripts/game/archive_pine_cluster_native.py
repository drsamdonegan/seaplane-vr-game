"""Archive completed native candidate preparation, including verifier corrections."""
from pathlib import Path
import gzip,hashlib,json,subprocess,zipfile

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'gates/pine-cluster-native';OUT=ROOT/'docs/audits/2026-09-08-pine-cluster-native'
HELPERS=['pine_cluster_native.py','pine_cluster_native.json','pine_cluster_mesh.py','verify_pine_cluster_native.py','archive_pine_cluster_native.py']

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf-8')

OUT.mkdir(parents=True,exist_ok=True);assert not (OUT/'evidence.zip').exists()
p=read(ROOT/'scripts/game/pine_cluster_native.json');assert p['phase']=='PREPARED_UNASSIGNED'
assert len(p['prepared_package_sha256'])==5
content=ROOT/'unreal/SeaplaneVR/Content'
actual={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.is_file() and f.suffix in ['.uasset','.umap']}
assert actual==read(WORK/'content-after-save.json') and len(actual)==1220
expected=read(ROOT/'gates/pine-forest-trial/content-after-fresh.json');assert all(actual[n]==v for n,v in expected.items())
assert all(actual[n]==v for n,v in p['prepared_package_sha256'].items())
unrelated=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json');assert all(sha(ROOT/n)==v for n,v in unrelated.items())
for folder in ['native-1','fresh-1']:
    exit=read(WORK/folder/'editor-exit.json');assert exit['process_absent'] and exit['normal_exit']
assert read(WORK/'native-correspondence.json')['result']=='PINE_CLUSTER_PUBLIC_NATIVE_CORRESPONDENCE_PASS'
for run in ['pine-cluster-audit-1','pine-cluster-fresh-audit-2']:
    d=ROOT/'gates/mcp'/run;r=read(d/'result.json');assert r['result']=='CLUSTER_AUDIT_PASS' and not r['dirty_after'] and r['actors']==334
    assert json.loads(gzip.decompress((d/'world-before.json.gz').read_bytes()))==json.loads(gzip.decompress((d/'world-after.json.gz').read_bytes()))
    assert len(r['assets_after'])==5 and not r['referencers'][p['destination']+'/'+p['asset_name']]
assert read(ROOT/'gates/mcp/pine-cluster-fresh-audit-1/result.json')['result']=='FAIL'
assert read(ROOT/'gates/mcp/pine-cluster-inspect-1/result.json')['result']=='FAIL'
builder=ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
assert builder.read_bytes().startswith(subprocess.check_output(['git','show','2c155d33:'+builder.relative_to(ROOT).as_posix()],cwd=ROOT))
for n in HELPERS:
    if n.endswith('.py'):compile((ROOT/'scripts/game'/n).read_text(encoding='utf-8-sig'),n,'exec')
write(WORK/'preservation.json',dict(result='PINE_CLUSTER_NATIVE_PREPARATION_PRESERVED',total_packages=1220,previous_packages_unchanged=1215,
    candidate_packages=p['prepared_package_sha256'],unrelated_preserved=unrelated,map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],
    scene_changed=False,trial_visual_cycles_used=2,AAA_accepted=False))
paths=[f for f in WORK.rglob('*') if f.is_file()]
paths += [f for d in (ROOT/'gates/mcp').glob('pine-cluster-*') if d.is_dir() for f in d.rglob('*') if f.is_file()]
paths += [ROOT/'scripts/game'/n for n in HELPERS]+[builder]
index=[]
with zipfile.ZipFile(OUT/'evidence.zip','x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in sorted(set(paths)):
        name=f.relative_to(ROOT).as_posix();z.write(f,name);index.append(dict(path=name,bytes=f.stat().st_size,sha256=sha(f)))
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    assert z.testzip() is None
    assert all(hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256'] for r in index)
write(OUT/'index.json',dict(result='PINE_CLUSTER_NATIVE_PREPARATION_ARCHIVED',zip_sha256=sha(OUT/'evidence.zip'),files=index,
    source_correspondence=read(WORK/'native-correspondence.json'),native_visual_accepted=False))
print(json.dumps(dict(result='PINE_CLUSTER_NATIVE_ARCHIVE_PASS',files=len(index),zip_bytes=(OUT/'evidence.zip').stat().st_size)))
