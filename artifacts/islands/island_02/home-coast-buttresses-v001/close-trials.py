"""Close rejected H228 art studies, proving the accepted H227 delivery is intact."""
from pathlib import Path
import json,hashlib,subprocess,shutil,datetime
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-wooded-relief-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'native-slot-release.json').exists(),'This finite native batch has already been released; do not replay closure.'
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
assert read(H/'editor-exit.json')==dict(pid=19044,exit_code=0)
assert read(H/'aaa228-connected-close-readonly.json')['result']=='CONNECTED_PREVIEW_SESSION_CLOSED'
assert read(H/'aaa228-connected-restore.json')['result']=='SAVED_H227_RESTORED'
assert read(H/'connected-trial-assets-removed.json')['result']=='UNASSIGNED_OWNED_TRIAL_ASSETS_REMOVED'
for path in read(H/'connected-trial-assets-removed.json')['removed']:
 assert not (R/('unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset')).exists()
assert read(H/'blender-closed.json')['pid']==13684
before=read(H/'before.json');assert sha(H/'dispatcher-before.py')==before['dispatcher_sha256'];shutil.copyfile(H/'dispatcher-before.py',R/'scripts/game/new_island_rock_patch_native.py');assert sha(R/'scripts/game/new_island_rock_patch_native.py')==before['dispatcher_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==before['map_sha256']
for path,digest in read(H/'protected-current.json').items():assert sha(R/path)==digest,path
for path,digest in read(P/'saved-manifest.json')['packages'].items():assert sha(R/path)==digest,path
subprocess.run(['git','diff','--exit-code','--quiet','--','unreal/SeaplaneVR/Content/SeaplaneVR/Islands/HomeUpperRim_V1/Clean_coast17.uasset'],cwd=R,check=True)
sources=[]
for name in ['revision01-source-manifest.json','source-manifest.json','connected-source-manifest.json']:
 proof=read(H/name);assert sha(Path(proof['source']))==proof['sha256'];sources.append(dict(file=Path(proof['source']).name,sha256=proof['sha256']))
 for row in proof.get('assets',{}).values():assert sha(Path(row['file']))==row['sha256']
delivery=read(P/'delivery.json')
for row in delivery['selectors']:assert sha(Path(row['file']))==row['sha256'] and read(Path(row['file']))['packaged_build']==delivery['archive']
assert sha(R/'gates/journey-package/build-home-wooded-relief-2/package.json')==delivery['package_sha256']
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=R,text=True).strip()
views=[dict(file=n,sha256=sha(H/n)) for n in ['restored03-buttress_coast.png','restored03-wooded_coast.png']]
for n in ['revision02-visual-review.json','connected-visual-review.json']:assert read(H/n)['native_accepted_for_delivery'] is False
r=dict(result='REJECTED_TRIALS_CLOSED',accepted_revision='H227',rejected_revisions=3,source_studies=sources,map_sha256=before['map_sha256'],scene_actors=682,protected_files_exact=len(read(H/'protected-current.json')),package_sha256=delivery['package_sha256'],archive=delivery['archive'],restored_views_reviewed=views,owned_trial_assets_removed=2,normal_launchers_unchanged=True,native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
release=dict(result='RELEASED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner_thread='01a099e6-8286-7080-9e11-e1a188f77df7',next_owner_thread='01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',scope='H228 three rejected coastal art studies closed; exact H227 scene and package remain current',map_sha256=r['map_sha256'],package_sha256=r['package_sha256'],archive=r['archive'],native_processes=0,protected_files_exact=r['protected_files_exact'],dispatcher_restored=True,whole_goal_accepted=False,flight_tests=False)
(H/'native-slot-release.json').write_text(json.dumps(release,indent=2),encoding='utf-8');print(json.dumps(r))
