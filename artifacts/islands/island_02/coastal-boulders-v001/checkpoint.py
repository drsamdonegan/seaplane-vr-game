"""Commit only the coastal trial, requested boulders, goal state and reviewed evidence."""
from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];T=H.with_name('coast-continuity-v001');A=R/'docs/audits/new-island/2026-09-21-coastal-boulders';AT=A.with_name('2026-09-21-coast-continuity')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');assert git('rev-parse','HEAD')==b['parent'];assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED';assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED';assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
paths=[R/p for p in ('.gitattributes','scripts/game/new_island_rock_patch_native.py','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','docs/goals/NEW-ISLAND-AAA-GOAL.md','unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')]
paths += [p for p in H.iterdir() if p.is_file() and p.suffix in ('.py','.json','.md','.ps1','.gz','.rollback')]
paths += [p for p in T.iterdir() if p.is_file() and p.suffix in ('.py','.json','.md','.png')]
paths += [T/p for p in ('DriftwoodCove_ShallowCorner02.blend','SM_Island02_ShallowCorner02.fbx','native-expectations.npz','proposal-closed.npz','expected-colors.npz','depth-atlas.npz','atlas-comparison.npz')]
paths += list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CoastContinuity_V1Trial').glob('*.uasset'))
paths += [p for a in (A,AT) for p in a.iterdir() if p.is_file()]
names=sorted(set(p.relative_to(R).as_posix() for p in paths));digests={p:sha(R/p) for p in names};assert set(git('diff','--cached','--name-only').splitlines()).issubset(names)
git('add','--',*names);actual=sorted(git('diff','--cached','--name-only').splitlines());assert actual==names,(set(names)-set(actual),set(actual)-set(names));git('diff','--cached','--check');lfs=[]
for p,d in digests.items():
 if git('check-attr','filter','--',p).endswith(': lfs'):assert 'oid sha256:'+d in git('show',':'+p);lfs.append(p)
git('commit','-m','Add giant limestone boulders around the island coast')
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==b['parent'];assert sorted(git('diff-tree','--no-commit-id','--name-only','-r',head).splitlines())==names
for p,d in digests.items():assert sha(R/p)==d,p
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in read(H/'launcher-selection.json')['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert not git('diff','--cached','--name-only');out=R/'gates/mcp/aaa85-boulders-checkpoint';out.mkdir();(out/'checkpoint-head-verified.json').write_text(json.dumps(dict(result='SCOPED_HEAD_VERIFIED',head=head,parent=b['parent'],files=digests,lfs=lfs,unrelated=len(b['unrelated']),whole_goal_accepted=False),indent=2)+'\n');print(json.dumps(dict(head=head,files=len(names),lfs=len(lfs),unrelated=len(b['unrelated']))))
