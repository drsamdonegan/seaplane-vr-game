"""Close an art-rejected trial without saving its preview or changing delivery."""
from pathlib import Path
import json,hashlib,subprocess,datetime
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert read(H/'aaa226-final2-close-readonly.json')['result']=='CROWN_SESSION_CLOSED'
assert read(H/'editor-exit.json')['exit_code']==0
assert subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue).Count"],text=True).strip()=='0'
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(H/'before.json')['map_sha256']
assert not (H/'saved-manifest.json').exists()
dispatcher=R/'scripts/game/new_island_rock_patch_native.py'
assert 'WOODLAND_RIDGE1_' in dispatcher.read_text()
dispatcher.write_bytes((H/'dispatcher-before.py').read_bytes())
assert sha(dispatcher)==read(H/'before.json')['dispatcher_sha256']
for path,digest in read(H/'protected-current.json').items():assert sha(R/path)==digest,path
for folder in ['seaplane-vr-game','seaplane-vr-playtest']:
 assert 'home-rocky-crown-1' in read(Path('C:/Users/User/Desktop')/folder/'tools/psvr2/.local/machine.json')['packaged_build']
source=read(H/'source-final.json');assert sha(Path(source['source']))==source['sha256'] and sha(H/source['proposal_file'])==source['proposal_sha256']
views=['candidate02-ridge_coast.png','candidate02-ridge_close.png','candidate02-ridge_inland.png','candidate02-home_aerial.png','restored-ridge_inland.png','restored-ridge_coast.png']
write(H/'visual-review.json',dict(result='REJECTED_AFTER_NATIVE_COMPARISON',native_accepted_for_delivery=False,whole_goal_accepted=False,views_reviewed=[dict(file=v,sha256=sha(H/v)) for v in views],findings=['Large exposed pale slab remains visually detached from the wooded landform when seen from inland.','Eight ledge trees improve planting but do not make the oversized rock group a broad wooded ridge.','Whole-island view still reads as a mostly uniform canopy with one isolated bright rock patch.','Accepted H225 crest restored and personally reviewed in two matched views.'],next_method='Author a broad asymmetric rise in the existing ground source, carry rooted woodland with it, and use restrained exposed limestone shoulders. Review whole-island silhouette before detail.',map_saved=False,package_built=False,flight_tests=False))
write(H/'closure-audit.json',dict(result='REJECTED_TRIAL_CLOSED',accepted_revision='H225',rejected_revision='H226',map_sha256=read(H/'before.json')['map_sha256'],source_sha256=source['sha256'],scene_actors=682,protected_files_exact=56,native_processes=0,dispatcher_restored=True,map_saved=False,package_built=False,normal_launchers='home-rocky-crown-1',flight_tests=False,whole_goal_accepted=False,close_transport_note='MCP transport closed as Unreal quit; native clean-close receipt and owned process exit 0 confirm closure.'))
write(H/'native-slot-release.json',dict(result='RELEASED',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner_thread='01a099e6-8286-7080-9e11-e1a188f77df7',next_owner_thread='01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',scope='H226 woodland ridge trial rejected; accepted H225 restored; no package changes',map_sha256=read(H/'before.json')['map_sha256'],native_processes=0,pending_native_calls=0,protected_files_exact=56,normal_launchers='home-rocky-crown-1',flight_tests=False))
print('H226 rejected trial closed; H225 exact, 56 protected files exact, native slot released.')
