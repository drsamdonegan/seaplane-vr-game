"""Pin AAA45 production and preserved AAA47 trial before sky inspection."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('reef-bed-v002');C=R/'gates/mcp/aaa48-sky-composition-native-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==read(R/'gates/mcp/aaa47-reef-bed-checkpoint/checkpoint-head-verified.json')['head']=='97efd16342df85a5165072b5bdd94f7330b5004b';base=read(P/'baseline.json');rows=read(P/'protected-before.json')
for path,digest in read(P/'preservation.json')['unassigned_trial_assets'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+path,sha256=digest,category='exact'))
for row in rows+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256']
base.update(parent=head,previous_turn='PROGRESS: rejected pilot diagnosed and next action changed to visible sky composition',source_cycles=0,native_cycles=0)
for name,data in [('baseline.json',base),('protected-before.json',rows)]:assert not(H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
shutil.copy2(P/'world-before.json.gz',H/'world-baseline.json.gz')
(C/'launch.ps1').write_text((R/'gates/mcp/aaa47-reef-bed-native-1/launch.ps1').read_text().replace('aaa47-reef-bed-native-1',C.name).replace('scratch/aaa47','scratch/aaa48').replace('cb389ed0ae702b985cb3a796854f404609974b30',head))
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();anchor=b"    if mode.startswith('REEF_BED2_'):";assert b.count(anchor)==1;p.write_bytes(b.replace(anchor,b"    if mode.startswith('SKY_COMPOSITION1_'):\n        sub='sky-composition-v001';mode=mode.removeprefix('SKY_COMPOSITION1_')\n    elif mode.startswith('REEF_BED2_'):"))
(H/'AUTHORING.md').write_text('''# AAA48 — visible sky and lagoon composition

Previous goal turn: investigative PROGRESS. ReefBed02 rejected/restored; its counts
remain source2/3 native3/3 and are not reset. Current production/launchers remain AAA45.
Inspect the current visible sky graph/texture/UV and matched new-island/home views.
The historical photographic source has a large pale blue area and small horizon clouds;
determine current coverage before editing. Preserve sun/exposure, accepted cliffs and
materials, trees/beach/water, gameplay and home. Author through serial Unreal MCP.
Controls: aaa48-sky-composition-native-1. No current art revision or acceptance yet.
''')
print('Pinned',len(rows),'protected and',len(base['external_files']),'external files; prepared sole native inspection.')
