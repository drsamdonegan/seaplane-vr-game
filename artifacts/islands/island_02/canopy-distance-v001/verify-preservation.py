"""Verify restored production and exact prior authored and unrelated files."""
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
for row in (read(H/'launcher-selection.json')['selectors'] if selected else b['selectors']):assert sha(Path(row['config']))==row['after_sha256'],row['config']
goal='docs/goals/NEW-ISLAND-AAA-GOAL.md'
before=subprocess.check_output(['git','show','HEAD:'+goal],cwd=R).decode('utf-8')
assert (R/goal).read_text(encoding='utf-8')==before,'NI-D12 goal unchanged'
exceptions={'.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md',goal,mapfile};counts={}
for checkpoint in ('aaa85-boulders-checkpoint/checkpoint-head-verified.json','aaa86-source-checkpoint/head-verified.json','aaa87-native-checkpoint/head-verified.json','aaa88-substrate-checkpoint/head-verified.json','aaa89-camp-checkpoint/head-verified.json','aaa90-camp-checkpoint/head-verified.json','aaa91-woodland-checkpoint/head-verified.json','aaa92-woodland-checkpoint/head-verified.json','aaa93-lagoon-checkpoint/head-verified.json','aaa94-lagoon-checkpoint/head-verified.json','aaa95-caustics-checkpoint/head-verified.json','aaa96-sunlight-checkpoint/head-verified.json','aaa97-sunlight-checkpoint/head-verified.json','aaa98-beach-light-checkpoint/head-verified.json','aaa99-beach-light-delivery-checkpoint/head-verified.json','aaa100-beach-limestone-checkpoint/head-verified.json','aaa101-beach-stone-delivery-checkpoint/head-verified.json','aaa102-cliffside-growth-checkpoint/head-verified.json','aaa103-cliffside-delivery-checkpoint/head-verified.json','aaa104-shrub-detail-checkpoint/head-verified.json','aaa105-shrub-delivery-checkpoint/head-verified.json','aaa106-ledge-grouping-checkpoint/head-verified.json','aaa107-compact-shrub-checkpoint/head-verified.json','aaa108-compact-delivery-checkpoint/head-verified.json','aaa109-shore-review-checkpoint/head-verified.json','aaa110-entrance-fields-checkpoint/head-verified.json','aaa111-entrance-delivery-checkpoint/head-verified.json','aaa112-arch-talus-checkpoint/head-verified.json','aaa113-arch-relief-checkpoint/head-verified.json','aaa114-startup-readiness-checkpoint/head-verified.json','aaa115-horizon-water-checkpoint/head-verified.json','aaa116-arch-footing-checkpoint/head-verified.json','aaa117-journey-review-checkpoint/head-verified.json','aaa118-arch-corner-checkpoint/head-verified.json','aaa119-arch-shading-checkpoint/head-verified.json','aaa120-arch-normal-checkpoint/head-verified.json','aaa121-integrated-checkpoint/head-verified.json','aaa122-camp-detail-checkpoint/head-verified.json','aaa123-beach-transition-checkpoint/head-verified.json','aaa124-beach-grading-checkpoint/head-verified.json','aaa125-beach-integration-checkpoint/head-verified.json','aaa126-beach-apron-checkpoint/head-verified.json','aaa127-beach-continuity-checkpoint/head-verified.json','aaa128-beach-remesh-checkpoint/head-verified.json','aaa129-beach-remesh-checkpoint/head-verified.json','aaa130-lagoon-palette-checkpoint/head-verified.json','aaa131-ocean-wave-checkpoint/head-verified.json','aaa132-shallow-colour-checkpoint/head-verified.json','aaa133-shore-arrival-checkpoint/head-verified.json','aaa134-aerial-cost-checkpoint/head-verified.json','aaa135-terrain-distance-checkpoint/head-verified.json','aaa136-terrain-distance-checkpoint/head-verified.json'):
 previous=read(R/'gates/mcp'/checkpoint)
 for name,digest in previous['files'].items():
  if name not in exceptions:assert sha(R/name)==digest,name
 counts[checkpoint]=len(set(previous['files'])-exceptions)
r=dict(result='INTEGRATED_PRESERVATION_PASS',pins=len(rows),prior_checkpoint_files=counts,external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=2,selected_new_package=selected,selected_existing_package_preserved=not selected,map_sha256=sha(R/mapfile),whole_goal_accepted=False);(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
