"""Check saved prototypes and exact production/unrelated-file preservation."""
from pathlib import Path
import hashlib, json, subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game'); H=Path(__file__).parent
OLD=H.with_name('sky-streak-v001')
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
baseline=read(H.with_name('home-render-cost-v001')/'baseline.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==baseline['map_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==read(OLD/'production-manifest.json')['built_data_sha256']
assert sha(R/'gates/journey-package/build-new-island-sky-seam-1/package.json')==baseline['package_sha256']
for path,digest in read(OLD/'production-manifest.json')['packages'].items(): assert sha(R/path)==digest
for row in baseline['selectors']['selectors']: assert sha(Path(row['config']))==row['after_sha256']
unrelated=read(OLD/'unrelated-before.json'); external=read(OLD/'external-preserved.json')['files']
for row in unrelated+external: assert sha(R/row['path'])==row['sha256'],row['path']
assert read(H/'aaa188-runtime-close/result.json')['result']=='NEAR_LEAF_FAMILY_PRODUCTION_RESTORED_CLOSED'
assert read(H/'pilot-fresh-verification.json')['result']=='SAVED_R2_FRESH_NATIVE_PASS'
assert read(H/'native-verification.json')['result']=='NEAR_LEAF_FAMILY_SOURCE_NATIVE_PASS'
assert read(H/'aaa188-runtime-timing-pilot/result.json')['result']=='NEAR_LEAF_FAMILY_TIMING_RESTORED'
family=read(H/'family-inputs.json')
for row in family: assert sha(Path(row['source']))==row['source_sha256'],row['name']
old_source=read(H.with_name('near-leaf-geometry-v001')/'source-inspection.json')
assert sha(Path(old_source['parent']))==old_source['parent_sha256']
prepared=read(H/'prepared.json')
for name,row in prepared.items():
    assert sha(Path(row['asset']))==row['sha256'],name
    if not row.get('reused_pilot'):
        manifest=read(H/name/'manifest.json')
        assert sha(H/name/'NearLeafFamily03.blend')==manifest['blend_sha256']
        assert manifest['source_sha256']==next(x['source_sha256'] for x in family if x['name']==name)
inputs={Path(row['path']).as_posix().lower():row for row in read(R/'gates/journey-package/build-new-island-sky-seam-1/build-inputs.json')['sources']}
meshes=[]
for path in read(H.with_name('home-approach-cost-v001')/'geometry-inventory.json')['meshes']:
    p=R/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset')
    row=inputs[p.as_posix().lower()]; assert sha(p)==row['sha256'],p; meshes.append(row)
(H/'mesh-preservation.json').write_text(json.dumps(meshes,indent=2)+'\n')
owners=[1168,19724,17304]
query='$ids='+','.join(map(str,owners))+'; @(Get-Process -Id $ids -ErrorAction SilentlyContinue).Count'
assert subprocess.check_output(['powershell','-NoProfile','-Command',query],text=True).strip()=='0'
report=dict(result='NEAR_LEAF_FAMILY_PRESERVED_PRODUCTION_UNCHANGED',map_sha256=baseline['map_sha256'],package_sha256=baseline['package_sha256'],selectors=2,unrelated_tracked=len(unrelated),unrelated_external=len(external),original_tree_meshes=len(meshes),original_source_variants=len(family),saved_native_prototypes=len(prepared),native_world_actors=625,released_pids=owners,production_changed=False,whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))
