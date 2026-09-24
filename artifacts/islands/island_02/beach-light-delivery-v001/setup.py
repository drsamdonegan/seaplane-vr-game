from pathlib import Path
import json,hashlib,subprocess,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=R/'artifacts/islands/island_02/beach-light-delivery-v001';P=H.with_name('sunlight-delivery-v001');S=H.with_name('beach-surface-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
b=read(S/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA98 shoreline-aware caustics saved/fresh-reviewed',saved=read(P/'production-manifest.json'))
assert b['parent']=='3a831b6b3c858f19ff18562062b06cf39062f587'
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n',encoding='utf-8')
for name in ('candidate.json','views.json','motion-config.json','performance-summary.json'):shutil.copyfile(S/name,H/name)
s=(S/'launch-owned.ps1').read_text(encoding='utf-8').replace('aaa98-beach-surface','aaa99-beach-light-delivery').replace('aaa97-sunlight-delivery','aaa98-beach-surface');(H/'launch-owned.ps1').write_text(s,encoding='utf-8')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();s=s.replace("    if mode.startswith('BEACH_SURFACE1_'):","    if mode.startswith('BEACH_LIGHT_DELIVERY1_'):\n        sub='beach-light-delivery-v001';mode=mode.removeprefix('BEACH_LIGHT_DELIVERY1_')\n    elif mode.startswith('BEACH_SURFACE1_'):");p.write_text(s,encoding='utf-8')
files=['build-owned.ps1','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','prepare-motion-chain.py','capture-motion-runtime.ps1','verify-motion.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','restore-build-logs.ps1','select-build.py']
for name in files:
 s=(P/name).read_text(encoding='utf-8').replace('new-island-lagoon-sunlight-1','new-island-beach-light-1').replace('runtime-lagoon-sunlight-','runtime-beach-light-').replace('aaa97-sunlight-package-1','aaa99-beach-light-package-1')
 if name=='verify-cook.py':
  s=s.replace("water=read(H/'candidate.json')","water=read(H.with_name('sunlight-delivery-v001')/'candidate.json')")
  s=s.replace("cliff=read(H.with_name('reflected-caustics-v001')/'candidate.json');include(cliff['parent']);include(cliff['material']);include(cliff['recipe']['atlas'])","cliff=read(H/'candidate.json');include(cliff['parent']);include(cliff['material']);include(read(H.with_name('reflected-caustics-v001')/'recipe.json')['atlas'])\nfor row in cliff['packages']:\n required.add('SeaplaneVR/Content/'+row['path'].split('unreal/SeaplaneVR/Content/',1)[1]);assert sha(R/row['path'])==row['sha256']")
 if name=='prepare-motion-chain.py':
  s=s.replace('aaa96-candidate-motion-2','aaa98-shore-motion-1').replace("defer(4,'SHOT SHOWUI", "defer(244 if index==0 else 4,'SHOT SHOWUI").replace("270 if p['index']==179 else 8","248 if index==0 else 270 if p['index']==179 else 8")
  s=s.replace('in-basin waterline path','beach-facing waterline path with240frames of initial post-teleport settling')
 if name=='select-build.py':
  s=s.replace('new-island-reflected-caustics-1','new-island-lagoon-sunlight-1').replace('with sheltered water illumination,moving reflected cliff caustics','with shoreline-aware reflected cliff caustics and sheltered water illumination')
 (H/name).write_text(s,encoding='utf-8')
s=(S/'verify-preservation.py').read_text(encoding='utf-8').replace("'aaa97-sunlight-checkpoint/head-verified.json')","'aaa97-sunlight-checkpoint/head-verified.json','aaa98-beach-light-checkpoint/head-verified.json')");(H/'verify-preservation.py').write_text(s,encoding='utf-8')
s=(P/'checkpoint.py').read_text(encoding='utf-8').replace('2026-09-22-sunlight-delivery','2026-09-22-beach-light-delivery').replace('aaa97-sunlight-checkpoint','aaa99-beach-light-delivery-checkpoint').replace('Deliver cliff-sheltered lagoon illumination in verified playable package','Deliver shoreline-aware cliff caustics in verified playable package');(H/'checkpoint.py').write_text(s,encoding='utf-8')
control=R/'gates/mcp/aaa99-beach-light-package-1';assert not control.exists();control.mkdir();rows=[]
for name,digest in b['unrelated'].items():
 p=R/name;rows.append(dict(path=name,sha256=digest))
 if name.endswith('OpenOrder.log'):
  target=control/'preserved'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
print('AAA99 delivery helpers prepared once')
