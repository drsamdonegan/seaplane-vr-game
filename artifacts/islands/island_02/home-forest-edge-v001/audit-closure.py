"""Close only after exact source, native, package and launcher verification."""
from pathlib import Path
import json,hashlib,subprocess,gzip
H=Path(__file__).absolute().parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');review=read(H/'visual-review.json');source=read(H/'source02-manifest.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']==delivery['map_sha256'];assert sha(Path(source['source']))==source['sha256']
for p,d in saved['packages'].items():assert sha(R/p)==d
protected=read(H/'protected-current.json')
for path,digest in protected.items():assert sha(R/path)==digest,path
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256'];assert sha(R/'gates/journey-package/build-home-forest-edge-1/package.json')==delivery['package_sha256']
assert not review['packaged_review_pending'] and not review['whole_goal_accepted']
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
for row in delivery['selectors']:assert sha(Path(row['file']))==row['sha256'] and read(Path(row['file']))['packaged_build']==delivery['archive']
assert read(R/'gates/journey-package/runtime-aaa231-scenery-1/result.json')['exit_code']==0 and read(H/'editor-exit.json')==dict(pid=read(H/'editor-owner.json')['pid'],exit_code=0);assert read(H/'aaa231-close-saved.json')['result']=='SAVED_FOREST_EDGE_SESSION_CLOSED';assert read(H/'blender-closed.json')['result']=='CLEAN_SAVED_BLENDER_CLOSED'
assert subprocess.check_output(['pwsh','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
contacts=read(H/'native-support.json');world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()));assert len(world['actors'])==685
assert contacts['result']=='FOREST_EDGE_STATIC_GROUND_SUPPORT_PASS' and contacts['rays']==12*source['shrubs'] and contacts['maximum_ground_error_cm']<.2
for asset,row in source['referenced_assets'].items():assert sha(Path(row['file']))==row['sha256']
assert source['previous_objects_exact']==96
assert read(H/'placement-fidelity.json')['result']=='PERSISTED_PLACEMENT_FIDELITY_PASS'
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip()
r=dict(result='SCOPED_DELIVERY_CLOSED',accepted_revision='H231',map_sha256=saved['map_sha256'],source_sha256=source['sha256'],scene_actors=685,protected_files_exact=len(protected),package_sha256=delivery['package_sha256'],packaged_scenery_views=6,ground_contact_rays=contacts['rays'],shrubs=source['shrubs'],native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print('H231 packaged forest-edge scenery delivery closed. NI-AAA incomplete.')
