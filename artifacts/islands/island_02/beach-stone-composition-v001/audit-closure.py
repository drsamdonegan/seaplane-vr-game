"""Verify the scoped scenery delivery and native closure before checkpointing."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];N=H.with_name('home-bank-column-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');review=read(H/'visual-review.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']==delivery['map_sha256']
assert saved['instances']==12 and saved['actor_count']==677 and saved['all_other_observed_scene_fields_exact']
assert not read(N/'review-rejected.json')['native_accepted_for_delivery']
assert read(N/'preview-closure.json')['map_sha256']==saved['map_sha256']
for path,digest in read(N/'original-assets.json').items():assert sha(R/path)==digest,path
for path,digest in read(H/'protected-current.json').items():assert sha(R/path)==digest,path
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256']
source=read(H/'source-manifest.json');assert sha(Path(source['source']))==source['sha256'] and sha(H/'proposal.json')==source['proposal_sha256']
assert sha(R/'gates/journey-package/build-beach-stone-composition-2/package.json')==delivery['package_sha256']
assert not review['packaged_review_pending']
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
for row in delivery['selectors']:assert read(Path(row['file']))['packaged_build']==delivery['archive']
assert read(R/'gates/journey-package/runtime-aaa221-scenery-1/result.json')['exit_code']==0 and read(H/'editor-exit.json')['exit_code']==0
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
r=dict(result='SCOPED_DELIVERY_CLOSED',map_sha256=saved['map_sha256'],changed_instance_translations=12,scene_actors=677,protected_files_exact=27,home_bank_trial_rejected=True,source_sha256=source['sha256'],package_sha256=delivery['package_sha256'],packaged_scenery_views=6,native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print('Scoped beach delivery closed; larger bank trial rejected; broader AAA goal remains active.')
