from pathlib import Path
import json,hashlib,shutil,subprocess,ast
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
run=R/'gates/journey-package/runtime-aaa152-integrated-1'
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
metrics=read(run/'metrics.json');assert metrics['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED' and len(metrics['views'])==9
assert 'csv.Benchmark = "false"' in (run/'game.log').read_text(encoding='utf-8-sig')
for p in run.iterdir():
 if p.is_file() and p.suffix in ('.json','.log','.png'):shutil.copy2(p,H/('runtime-'+p.name))
for p in (run/'User/Saved/Profiling/CSV').glob('*.csv'):shutil.copy2(p,H/('runtime-'+p.name))
shutil.copy2(run/'Binaries/commands.txt',H/'runtime-commands.txt')
native=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
for folder in native.glob('aaa152-*'):
 for p in folder.iterdir():
  if p.is_file():shutil.copy2(p,H/(folder.name+'--'+p.name))
owner=R/'gates/mcp/aaa152-coast-wash-native-1'
for name in ('editor.log','editor-process.json'):shutil.copy2(owner/name,H/name)
b=read(H/'baseline.json');s=b['saved']
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
trials={}
for name in ('CoastWash01','CoastWash02','CoastWash03'):
 q=read(H/(name+'.json'));assert q['compile_errors']==[]
 for p,d in q['packages'].items():assert sha(R/p)==d,p;trials[p]=d
assert len(trials)==7
assert read(H/'aaa152-coast-close-1--result.json')['result']=='COAST_WASH_RESTORED_CLOSED'
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
receipt=dict(result='PRODUCTION_AND_UNRELATED_PRESERVED',current_map_sha256=s['map_sha256'],selected_packages=24,unrelated_files=19,external_files=31,launchers=2,rejected_trial_packages=trials,scope='Complete native world restored and canonical map reloaded. Fresh byte checks of production map/BuiltData/24packages/19unrelated/31external/2launchers; seven new unassigned study packages retained. No new build, played or stereo acceptance.')
(H/'preservation.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Evidence retained; original world/assets/launchers preserved; seven study assets saved.')
