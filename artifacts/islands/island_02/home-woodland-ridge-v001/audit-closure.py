"""Verify source, native scene, delivery identity, foreign files and native closure."""
from pathlib import Path
import json,hashlib,subprocess,gzip
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');review=read(H/'visual-review.json');source=read(H/'source-final.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']==delivery['map_sha256']
assert sha(Path(source['source']))==source['sha256'] and sha(H/source['proposal_file'])==source['proposal_sha256']
for row in source['assets'].values():assert sha(Path(row['file']))==row['sha256']
protected=read(H/'protected-current.json')
for path,digest in protected.items():assert sha(R/path)==digest,path
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256']
assert sha(R/'gates/journey-package/build-home-woodland-ridge-1/package.json')==delivery['package_sha256']
assert not review['packaged_review_pending'] and not review['whole_goal_accepted']
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
for row in delivery['selectors']:assert read(Path(row['file']))['packaged_build']==delivery['archive']
assert read(R/'gates/journey-package/runtime-aaa226-scenery-1/result.json')['exit_code']==0 and read(H/'editor-exit.json')['exit_code']==0
assert read(H/'blender02-closed.json')['result']=='CLEAN_SAVED_BLENDER_CLOSED'
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
contacts=read(H/'contacts-final.json');world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()));assert len(world['actors'])==687
r=dict(result='SCOPED_DELIVERY_CLOSED',accepted_revision='H226',map_sha256=saved['map_sha256'],source_sha256=source['sha256'],scene_actors=687,protected_files_exact=len(protected),package_sha256=delivery['package_sha256'],packaged_scenery_views=6,rock_contacts=len(contacts['rock_contacts']),plant_contacts=len(contacts['plant_contacts']),nearby_retained_roots=len(contacts['retained_roots']),native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print('H226 packaged scenery delivery closed. NI-AAA incomplete.')
