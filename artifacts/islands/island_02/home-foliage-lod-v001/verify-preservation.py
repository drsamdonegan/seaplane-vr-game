from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('sky-streak-v001');PREV=H.with_name('near-leaf-family-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
baseline=read(H.with_name('home-render-cost-v001')/'baseline.json');prod=read(OLD/'production-manifest.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==baseline['map_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==prod['built_data_sha256']
assert sha(R/'gates/journey-package/build-new-island-sky-seam-1/package.json')==baseline['package_sha256']
for path,digest in prod['packages'].items():assert sha(R/path)==digest
for row in baseline['selectors']['selectors']:assert sha(Path(row['config']))==row['after_sha256']
unrelated=read(OLD/'unrelated-before.json');external=read(OLD/'external-preserved.json')['files']
for row in unrelated+external:assert sha(R/row['path'])==row['sha256'],row['path']
assert read(H/'aaa189-close/result.json')['result']=='HOME_FOLIAGE_PRODUCTION_RESTORED_CLOSED'
assert read(H/'aaa189-profile-finish/result.json')['result']=='GPU_PROFILE_SETTINGS_RESTORED'
assert read(H/'fresh-saved-verification.json')['result']=='FOUR_SAVED_NEAR_LEAF_PROTOTYPES_FRESH_VERIFIED'
assert read(H/'package-summary.json')['result']=='PACKAGED_CAMERA_AND_SCENE_PROFILE_EVIDENCE_VERIFIED'
for row in read(PREV/'family-inputs.json'):assert sha(Path(row['source']))==row['source_sha256']
for row in read(PREV/'prepared.json').values():assert sha(Path(row['asset']))==row['sha256']
meshes=read(PREV/'mesh-preservation.json')
for row in meshes:assert sha(Path(row['path']))==row['sha256']
owners=[9616,22324];query='$ids='+','.join(map(str,owners))+'; @(Get-Process -Id $ids -ErrorAction SilentlyContinue).Count'
assert subprocess.check_output(['powershell','-NoProfile','-Command',query],text=True).strip()=='0'
report=dict(result='FOLIAGE_LOD_DIAGNOSIS_PRESERVED_PRODUCTION',map_sha256=baseline['map_sha256'],package_sha256=baseline['package_sha256'],selectors=2,original_meshes=len(meshes),source_variants=18,saved_unassigned_prototypes=4,unrelated_tracked=len(unrelated),unrelated_external=len(external),restored_native_actors=625,released_pids=owners,production_changed=False,whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
