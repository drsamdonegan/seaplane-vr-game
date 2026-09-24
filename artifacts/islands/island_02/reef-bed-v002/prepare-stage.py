from pathlib import Path
import json,hashlib,subprocess,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('reef-bed-v001');C=R/'gates/mcp/aaa47-reef-bed-source-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==read(R/'gates/mcp/aaa46-reef-bed-checkpoint/checkpoint-head-verified.json')['head']=='cb389ed0ae702b985cb3a796854f404609974b30';base=read(P/'baseline.json');rows=read(P/'protected-before.json')
for row in rows+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256']
base.update(parent=head,previous_turn='PROGRESS: rejected visual candidate supplied verified diagnosis and changed next action',prior_visual_failure=True,source_cycles_before=1,native_cycles_before=1)
for p in [R/'artifacts/environment/shore-rocks-v1/SM_ShoreLedge_01.blend',R/'artifacts/environment/shore-rocks-v1/manifest.json',R/'artifacts/environment/shore-rocks-v1/placement-geometry.json']:
 rows.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),category='exact'))
for name,data in [('baseline.json',base),('protected-before.json',rows)]:assert not(H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
for n in ('world-baseline.json.gz','seabed-survey.json','existing-reef.json'):shutil.copy2(P/n,H/n)
(C/'launch.ps1').write_text((R/'gates/mcp/aaa46-reef-bed-source-1/launch.ps1').read_text().replace('aaa46-reef-bed-source-1','aaa47-reef-bed-source-1'))
(H/'AUTHORING.md').write_text('''# AAA47 — fractured bedrock pilot, same seabed study

Previous turn made investigative PROGRESS: visual candidate1 failed, production restored.
Source/native counters remain1/3. Do not repeat the enlarged rounded-pebble scatter.
AAA45 production map/master/launchers remain current. Inspect existing CC0 coastal ledge
source and native assets; fit a small low bedrock pilot against the actual terrain.
Use separate native group/material. Preserve599shore stones, current8509master objects,
all18current tree derivatives, BeachTufts02, accepted cliffs and all navigation.
No new visual acceptance. Official Blender MCP control aaa47-reef-bed-source-1.
''')
print('Pinned',len(rows),'protected/31external; sole Blender source control prepared')
