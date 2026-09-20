from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'unreal/SeaplaneVR/Content';P=H.with_name('beach-occlusion-v001')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).splitlines()
s=json.loads((P/'saved-manifest.json').read_text());combat=json.loads((R/'gates/combat/verification.json').read_text());assert combat['result']=='BUILD_TESTS_PACKAGE_STARTUP_PASS'
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']==combat['map_sha256'];assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
for row in combat['selectors']:assert sha(Path(row['config']))==row['after_sha256']
paths=set(git('diff','--name-only'))|set(git('ls-files','--others','--exclude-standard','--','unreal/SeaplaneVR/Source','unreal/SeaplaneVR/Config','unreal/SeaplaneVR/Content/Python','unreal/SeaplaneVR/Content/SeaplaneVR/Combat','scripts/game/*combat*','scripts/game/*Combat*','docs/COMBAT.md'))
paths.discard('docs/goals/GAME-STATE.md');rows=[dict(path=p,sha256=sha(R/p)) for p in sorted(paths) if (R/p).is_file()]
r=dict(result='COMBAT_RELEASE_RECONCILED',head=git('rev-parse','HEAD')[0],map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],preserve_external_files=rows,external_game_state_before_sha256=sha(R/'docs/goals/GAME-STATE.md'),selectors=combat['selectors'],current_build=combat['package']['archive'],combat_receipt_sha256=sha(R/'gates/combat/verification.json'),native_owner_started=False)
assert not (H/'resume-baseline.json').exists();(H/'resume-baseline.json').write_text(json.dumps(r,indent=2)+'\n');(H/'GAME-STATE-after-combat.md').write_bytes((R/'docs/goals/GAME-STATE.md').read_bytes());print(json.dumps({k:v for k,v in r.items() if k not in ('preserve_external_files','selectors')}));print('Protected external files:',len(rows))
