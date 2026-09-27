from pathlib import Path
import json,hashlib,subprocess,gzip
H=Path(__file__).absolute().parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');source=read(H/'source-manifest.json');review=read(H/'visual-review.json');protected=read(H/'protected-current.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']==delivery['map_sha256'];assert sha(Path(source['source']))==source['sha256'];assert source['original_objects_exact']==189
for p,d in saved['packages'].items():assert sha(R/p)==d
for p,d in protected.items():assert sha(R/p)==d,p
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256'];assert sha(R/'gates/journey-package/build-home-soil-rim-1/package.json')==delivery['package_sha256'];assert not review['packaged_review_pending'] and not review['whole_goal_accepted'];assert len(review['packaged_views_reviewed'])==6
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
for row in delivery['selectors']:assert sha(Path(row['file']))==row['sha256'] and read(Path(row['file']))['packaged_build']==delivery['archive']
assert read(R/'gates/journey-package/runtime-aaa232-scenery-1/result.json')['exit_code']==0;assert read(H/'editor-exit.json')==dict(pid=read(H/'editor-owner.json')['pid'],exit_code=0);assert read(H/'aaa232-close-saved.json')['result']=='SAVED_SOIL_RIM_SESSION_CLOSED';assert read(H/'blender-closed.json')['result']=='CLEAN_SAVED_BLENDER_CLOSED'
assert subprocess.check_output(['pwsh','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0';assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip();assert read(H/'root-mask-verification.json')['result']=='ROOT_MASK_GRAPH_PRESERVATION_PASS'
r=dict(result='SCOPED_DELIVERY_CLOSED',accepted_revision='H232',map_sha256=saved['map_sha256'],source_sha256=source['sha256'],scene_actors=685,protected_files_exact=len(protected),package_sha256=delivery['package_sha256'],packaged_scenery_views=6,materials=5,changed_bindings=21,geometry_unchanged=True,native_processes=0,flight_tests=False,whole_goal_accepted=False);(H/'closure-audit.json').write_text(json.dumps(r,indent=2)+'\n');print('Scoped H232 environment correction closed; NI-AAA remains incomplete.')
