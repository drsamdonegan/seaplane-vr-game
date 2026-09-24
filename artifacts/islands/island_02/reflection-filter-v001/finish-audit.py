"""Retain the native study, qualify the candidate, and preserve current production."""
from pathlib import Path
import json,hashlib,shutil,zipfile,subprocess,ast
H=Path(__file__).parent;R=H.parents[3];native=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for p in H.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
b=read(H/'baseline.json');s=b['saved'];q=read(H/'ReflectionFilter01.json')
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
for p,d in q['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
assert read(H/'saved-assets-16856.json')['signature']==q['signature']
assert read(H/'performance.json')['result']=='COMPLETE_2880_FRAME_ABBA_DATA'
assert read(H/'motion-verification.json')['result']=='BOTH_SAMPLED_EDITOR_GLIDES_VERIFIED'
for name in ['aaa154-close-1','aaa154-close-fresh']:assert read(native/name/'result.json')['result']=='REFLECTION_FILTER_RESTORED_CLOSED'
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
files=[]
for folder in sorted(native.glob('aaa154-*')):
 for p in folder.rglob('*'):
  if p.is_file():files.append((p,p.relative_to(native).as_posix()))
for i in [1,2]:
 folder=R/f'gates/mcp/aaa154-reflection-filter-native-{i}'
 for name in ['editor.log','editor-process.json']:files.append((folder/name,folder.name+'/'+name))
archive=H/'native-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in files:z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png' else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for p,name in files:
  with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(p)
(H/'native-evidence-manifest.json').write_text(json.dumps(dict(archive_sha256=sha(archive),files={name:sha(p) for p,name in files}),indent=2)+'\n')
for folder in native.glob('aaa154-*'):
 for p in folder.glob('*.png'):
  if not p.name.startswith('native-'):shutil.copy2(p,H/(folder.name+'--'+p.name))
selection=dict(result='REFLECTION_FILTER01_QUALIFIED_FOR_DELIVERY',candidate='ReflectionFilter01',signature=q['signature'],packages=q['packages'],compile_errors=q['compile_errors'],statistics=q['statistics'],visual_review='Agent selection after matched lagoon/jetty/arch/aerial views, settled home comparison, sampled original/candidate glides and fresh-session view. Less harsh fine reflection detail, broader ripples retained. Not final user acceptance.',performance='12 native ABBA profiles,240rows each. Average candidate-original GPU median differences: float -0.047025ms; arch +0.050875ms; aerial +0.238225ms. Editor mono only.',fresh_editor_pid=16856,promoted=False,package_pending=True,whole_goal_accepted=False,next='Apply this exact candidate binding reversibly, preserve625world except material slot, save/reopen with rollback, verify fresh canonical state, cook/package/launch then select both launchers only after verification. No additional shader variants required by current evidence.')
(H/'qualification.json').write_text(json.dumps(selection,indent=2)+'\n')
receipt=dict(result='PRODUCTION_AND_UNRELATED_PRESERVED',production_map_sha256=s['map_sha256'],selected_production_packages=24,unrelated_files=19,external_files=31,launchers=2,saved_unassigned_candidate_packages=q['packages'],native_world_actors=625,scope='Both native sessions restored canonical production world. New candidate assets saved/fresh verified; production map/geometry/collision/controls/launchers unchanged. No new package or final goal acceptance.')
(H/'preservation.json').write_text(json.dumps(receipt,indent=2)+'\n');print('Qualified unassigned candidate; exact production preserved; raw archive',len(files),'files verified.')
