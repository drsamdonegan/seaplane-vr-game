"""Close the native art increment while keeping packaged delivery explicitly pending."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
s=read(H/'saved-manifest.json');source=read(H/'source-manifest.json')
assert s['actor_count']==677 and s['changed_mesh_bindings']==3 and s['dressing_translations']==124 and s['all_other_scene_fields_exact']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
for p,d in read(H/'original-assets.json').items():assert sha(R/p)==d,p
assert sha(Path(source['source']))==source['sha256']
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256']
assert read(H/'editor-exit.json')['exit_code']==0 and read(H/'blender-closed.json')['closed']
assert read(H/'native-fidelity.json')['triangles']==987473 and read(H/'contacts-final.json')['rays']==632
assert read(H/'persisted-review.json')['reviewed']
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
delivery=read(H.with_name('beach-stone-composition-v001')/'delivery.json')
for row in delivery['selectors']:assert read(Path(row['file']))['packaged_build']==delivery['archive']
protected=read(H/'protected-current.json');changed=[p for p,d in protected.items() if sha(R/p)!=d]
# Other tasks may prepare code while this task owns the editor. Record divergence;
# never restore another owner's source from an older scenery checkpoint.
r=dict(result='SCOPED_NATIVE_AUTHORING_CLOSED',map_sha256=s['map_sha256'],source_sha256=source['sha256'],mesh_bindings=3,dressing_translations=124,scene_actors=677,original_assets_exact=len(read(H/'original-assets.json')),protected_files_exact=len(protected)-len(changed),concurrent_protected_changes=changed,native_processes=0,selected_package=delivery['archive'],new_scenery_packaged=False,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print(json.dumps(r))
