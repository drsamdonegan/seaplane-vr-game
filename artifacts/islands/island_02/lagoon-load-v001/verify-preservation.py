"""Verify the sole map promotion plus exact prior authored and unrelated files."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];B=H.with_name('coastal-boulders-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
cache={}
def sha(p):
 if str(p) in cache:return cache[str(p)]
 with p.open('rb') as f:cache[str(p)]=hashlib.file_digest(f,'sha256').hexdigest()
 return cache[str(p)]
b=read(H/'baseline.json');rows=read(B/'protected-before.json');mapfile='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
for row in rows:
 expected=(read(H/'production-manifest.json') if (H/'production-manifest.json').exists() else b['saved'])['map_sha256'] if row['path']==mapfile else row['sha256'];assert sha(R/row['path'])==expected,row['path']
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
selected=(H/'launcher-selection.json').exists()
for row in (read(H/'launcher-selection.json')['selectors'] if selected else b['selectors']):assert sha(Path(row['config']))==row['after_sha256' if selected else 'sha256'],row['config']
goal='docs/goals/NEW-ISLAND-AAA-GOAL.md'
before=subprocess.check_output(['git','show','HEAD:'+goal],cwd=R).decode('utf-8')
added='''
**Latest user direction, NI-D12 (2026-09-21):** add beautiful moving, flowing water
caustics on the rock cliff faces: sunlight reflected from the lagoon should cast
rippled light above the waterline. Use gentle organic motion, believable scale,
soft height/distance fades and localized receivers. Preserve accepted rock detail,
the home environment and the existing underwater caustics. Review actual moving
Unreal views and the current playable delivery, not only a static shader preview.
'''
current=(R/goal).read_text(encoding='utf-8');assert current.count(added)==1 and current.replace(added,'')==before,'Only authorized NI-D12 goal addition'
exceptions={'.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md',goal,mapfile};counts={}
for checkpoint in ('aaa85-boulders-checkpoint/checkpoint-head-verified.json','aaa86-source-checkpoint/head-verified.json','aaa87-native-checkpoint/head-verified.json','aaa88-substrate-checkpoint/head-verified.json','aaa89-camp-checkpoint/head-verified.json','aaa90-camp-checkpoint/head-verified.json','aaa91-woodland-checkpoint/head-verified.json','aaa92-woodland-checkpoint/head-verified.json','aaa93-lagoon-checkpoint/head-verified.json'):
 previous=read(R/'gates/mcp'/checkpoint)
 for name,digest in previous['files'].items():
  if name not in exceptions:assert sha(R/name)==digest,name
 counts[checkpoint]=len(set(previous['files'])-exceptions)
r=dict(result='INTEGRATED_PRESERVATION_PASS',pins=len(rows),prior_checkpoint_files=counts,external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=2,selected_new_package=selected,map_sha256=sha(R/mapfile),whole_goal_accepted=False);(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
