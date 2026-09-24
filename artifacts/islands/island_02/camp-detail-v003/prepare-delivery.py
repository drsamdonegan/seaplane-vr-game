from pathlib import Path
import json,hashlib,shutil,subprocess
R=Path.cwd();H=R/'artifacts/islands/island_02/camp-detail-v003';P=H.with_name('horizon-water-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name in ['build-owned.ps1','capture-runtime.ps1','prepare-runtime.py','summarize-runtime.py','check-combat-startup.py','verify-runtime-startup.py','reverify-package.py','restore-build-logs.ps1']:
 s=(P/name).read_text(encoding='utf-8').replace('new-island-horizon-water-1','new-island-camp-detail-1').replace('runtime-horizon-water-review-1','runtime-camp-detail-review-1').replace('aaa115-horizon-package-1','aaa122-camp-package-1')
 (H/name).write_text(s,encoding='utf-8')
s=(P/'verify-cook.py').read_text(encoding='utf-8').replace('build-new-island-horizon-water-1','build-new-island-camp-detail-1').replace("read(H/'HorizonFiltered01.json')","read(H.with_name('horizon-water-v001')/'HorizonFiltered01.json')")
(H/'verify-cook.py').write_text(s,encoding='utf-8')
gate=R/'gates/mcp/aaa122-camp-package-1';back=Path('D:/SeaplaneVR-Authoring/new-island/gates/aaa122-camp-package-1');assert not gate.exists() and not back.exists();back.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{gate}' -Target '{back}' | Out-Null"],check=True)
rows=[]
for name,digest in read(H/'baseline.json')['unrelated'].items():
 p=R/name;assert sha(p)==digest;dest=gate/'preserved'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);assert sha(dest)==digest;rows.append(dict(path=name,sha256=digest))
(gate/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
s=(H.with_name('integrated-review-v001')/'verify-preservation.py').read_text().replace("'aaa120-arch-normal-checkpoint/head-verified.json'):","'aaa120-arch-normal-checkpoint/head-verified.json','aaa121-integrated-checkpoint/head-verified.json'):")
(H/'verify-preservation.py').write_text(s)
text='''**AAA122 — IN PROGRESS: tent revision integrated; playable delivery pending.**
Previous AAA121 PROGRESS: integrated review identified simplified camp cloth.
H122=artifacts/islands/island_02/camp-detail-v003; parent b5966713.
Source ef73d399 / FBX bbc28f20: four reinforced guy patches with eyelets and one
sewn roof repair; original tent vertices/faces/UVs and other two source props exact.
Tent03=31664tri vs27068, all within original bounds. Blender15896 closed.
Native24344 imported/saved11packages; every triangle position/UV verified. Main
Canvas03 adds bleaching/rain/hem weathering; Repair04 removes compressed full-roof
creases seen in Repair03. Five stills and three of42actual orbit frames reviewed.
Six peg contacts, original support triangles and roof collision pass. Mono close
ABAB600frames/phase averages8.2067/8.20325ms: no measurable added GPU cost, not VR.
Production saved/reloaded then fresh17324 verified exact625world and package/graph
hashes. Map f5742161366e4250de59bd6818c5e71db0f89c6a88f8a09a08a9e50866272383;
BuiltData148e438f unchanged. Rollback JourneyBeforeCampDetail.umap.rollback is AAA115.
Native17324 closing; inspect real process before starting package. Both launchers
still select horizon-water-1. Next build new-island-camp-detail-1 to D; verify current
source/cook/archive, capture camp/cloth/lagoon views and startup, then select both
launchers. No C++/Blueprint change; retain19unrelated files including build-log backups.
NI-AAA ACTIVE; normal played journey, headset and final user visual acceptance open.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA122 —');b=s.index('**AAA121 —',a);p.write_text(s[:a]+text+'\n'+s[b:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')
print('Delivery helpers, unrelated backups and resumable state written.')
