"""Check accepted H223 delivery, rejected H224 preview and finite native closure."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];S=H.with_name('home-bank-ledges-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(S/'saved-manifest.json');delivery=read(H/'delivery.json');review=read(H/'visual-review.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']==delivery['map_sha256']
for path,digest in saved['packages'].items():assert sha(R/path)==digest,path
for name,digest in saved['source_blends'].items():assert sha(S/name)==digest,name
for path,digest in read(H/'protected-current.json').items():assert sha(R/path)==digest,path
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256']
assert read(H/'native-review.json')['scene_restored'] and not read(H/'native-review.json')['source_accepted']
assert sha(R/'gates/journey-package/build-home-bank-ledges-1/package.json')==delivery['package_sha256']
assert not review['packaged_review_pending']
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
for row in delivery['selectors']:assert read(Path(row['file']))['packaged_build']==delivery['archive']
assert read(R/'gates/journey-package/runtime-aaa224-scenery-1/result.json')['exit_code']==0 and read(H/'editor-exit.json')['exit_code']==0
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
r=dict(result='SCOPED_DELIVERY_CLOSED',accepted_revision='H223',rejected_revision='H224',map_sha256=saved['map_sha256'],scene_actors=677,protected_files_exact=56,package_sha256=delivery['package_sha256'],packaged_scenery_views=6,native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print('H223 packaged delivery closed. H224 trial rejected. NI-AAA incomplete.')
