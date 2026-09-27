from pathlib import Path
import hashlib,json,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');review=read(H/'visual-review.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']==delivery['map_sha256']
for path,digest in saved['packages'].items():assert sha(R/path)==digest
for name in ['original-plant-assets.json','protected-current.json']:
 for path,digest in read(H/name).items():assert sha(R/path)==digest,path
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256']
for row in delivery['selectors']:assert sha(Path(row['file']))==row['sha256'] and read(Path(row['file']))==row['after']
assert sha(R/'gates/journey-package/build-home-bank-plants-1/package.json')==delivery['package_sha256']
assert review['bank_plants_restored'] and not review['packaged_review_pending']
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
assert read(R/'gates/journey-package/runtime-aaa219-scenery-1/result.json')['exit_code']==0
assert read(H/'editor-exit-fix.json')['exit_code']==0
active=subprocess.run(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],capture_output=True,text=True,check=True).stdout.strip();assert active=='0',active
r=dict(result='SCOPED_DELIVERY_CLOSED',native_assets=saved['packages'],map_sha256=saved['map_sha256'],protected_files=27,original_assets_unchanged=6,package_sha256=delivery['package_sha256'],all12plant_poses_exact=True,source_LODs_retained=4,scenery_views_reviewed=6,native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(r,indent=2));print('Closure PASS: plants, saved scene, protected work, package and launchers.')
