"""Verify delivery and unrelated work after read-only packaged/native diagnosis."""
from pathlib import Path
import hashlib, json, subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
H=R/'artifacts/islands/island_02/near-leaf-geometry-v001'
OLD=H.with_name('sky-streak-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
baseline=read(H.with_name('home-render-cost-v001')/'baseline.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==baseline['map_sha256']
assert sha(R/'gates/journey-package/build-new-island-sky-seam-1/package.json')==baseline['package_sha256']
for path,digest in read(OLD/'production-manifest.json')['packages'].items():assert sha(R/path)==digest
for row in baseline['selectors']['selectors']:assert sha(Path(row['config']))==row['after_sha256']
unrelated=read(OLD/'unrelated-before.json');external=read(OLD/'external-preserved.json')['files']
for row in unrelated+external:assert sha(R/row['path'])==row['sha256'],row['path']
assert read(H/'aaa187-close/result.json')['result']=='NEAR_LEAF_ORIGINAL_WORLD_RESTORED_CLOSED'
source=read(H/'source-inspection.json')
for key in ['source','parent']:assert sha(Path(source[key]))==source[key+'_sha256']
native=read(H/'native-import.json');assert sha(Path(native['asset']))==native['sha256']
assert read(H/'native-verification.json')['result']=='NEAR_LEAF_SOURCE_NATIVE_PASS'
assert read(H/'motion-verification.json')['result']=='SPARSE_NATIVE_MOVING_CAMERAS_VERIFIED'
for folder in [H,H/'local']:
 row=read(folder/'manifest.json');assert sha(folder/row.get('blend_name','NearLeafGeometry01.blend'))==row['blend_sha256']
inputs={Path(row['path']).as_posix().lower():row for row in read(R/'gates/journey-package/build-new-island-sky-seam-1/build-inputs.json')['sources']}
mesh_rows=[]
for path in read(H.with_name('home-approach-cost-v001')/'geometry-inventory.json')['meshes']:
    p=R/'unreal/SeaplaneVR/Content'/(path.split('.')[0][6:]+'.uasset')
    row=inputs[p.as_posix().lower()];assert sha(p)==row['sha256'],p;mesh_rows.append(row)
(H/'mesh-preservation.json').write_text(json.dumps(mesh_rows,indent=2)+'\n')
owners=[19028,15616]
query='$ids='+','.join(map(str,owners))+'; @(Get-Process -Id $ids -ErrorAction SilentlyContinue).Count'
assert subprocess.check_output(['powershell','-NoProfile','-Command',query],text=True).strip()=='0'
report=dict(result='NEAR_LEAF_PROTOTYPE_PRESERVED_PRODUCTION_UNCHANGED',map_sha256=baseline['map_sha256'],package_sha256=baseline['package_sha256'],selectors=2,unrelated_tracked=len(unrelated),unrelated_external=len(external),original_tree_meshes=len(mesh_rows),native_world_actors=625,released_pids=owners,production_changed=False,whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
