"""Update the live queue and verify prior content remains exact."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coastal-boulders-v001');A=R/'docs/audits/new-island/2026-09-21-camp-geometry'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
note=(H/'RESUME.md').read_text(encoding='utf-8').strip()
state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8');start=s.index('Updated 2026-09-21. **NI-AAA priority:');end=s.index('**AAA85 — giant coastal boulders delivered;',start)
state.write_text(s[:start]+'Updated 2026-09-21. **NI-AAA priority: AAA89 camp study saved; fresh moving review next.**\n\n'+note+'\n\n'+s[end:],encoding='utf-8')
prompt=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=prompt.read_text(encoding='utf-8');start=s.index('**AAA88 —');end=s.index('**AAA85 —',start);prompt.write_text(s[:start]+note+'\n\n'+s[end:],encoding='utf-8')
(A/'README.md').write_text('# Camp geometry revision\n\n'+note+'\n\nTen inspected native images are pinned by viewed-images.json. The camp study is unpromoted; original scene is restored. Full methods and exact next action are in artifacts/islands/island_02/camp-geometry-v002/AUTHORING.md.\n',encoding='utf-8')
attrs=R/'.gitattributes';s=attrs.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/camp-geometry-v002/*.fbx','artifacts/islands/island_02/camp-geometry-v002/*.gz','artifacts/islands/island_02/camp-geometry-v002/*.npz','artifacts/islands/island_02/camp-geometry-v002/*.blend','docs/audits/new-island/2026-09-21-camp-geometry/*.png'):
 line=pattern+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
attrs.write_text(s,encoding='utf-8')
b=read(P/'baseline.json');rows=read(P/'protected-before.json');mapfile='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
for row in rows:
 expected=read(P/'production-manifest.json')['map_sha256'] if row['path']==mapfile else row['sha256']
 assert sha(R/row['path'])==expected,row['path']
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in read(P/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256'],row['config']
exceptions={'.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'};counts={}
for checkpoint in ('aaa85-boulders-checkpoint/checkpoint-head-verified.json','aaa86-source-checkpoint/head-verified.json','aaa87-native-checkpoint/head-verified.json','aaa88-substrate-checkpoint/head-verified.json'):
 previous=read(R/'gates/mcp'/checkpoint)
 for name,digest in previous['files'].items():
  if name not in exceptions:assert sha(R/name)==digest,name
 counts[checkpoint]=len(set(previous['files'])-exceptions)
result=dict(result='CURRENT_PRODUCTION_PRESERVED',parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),pins=len(rows),prior_checkpoint_files=counts,external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=2,map_sha256=sha(R/mapfile),whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
