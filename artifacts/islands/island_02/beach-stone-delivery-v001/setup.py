from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-light-delivery-v001');S=H.with_name('beach-limestone-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(S/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA100 scanned stone/contact candidate saved and freshly verified',saved=read(P/'production-manifest.json'))
assert b['parent']=='272072e3cd24cd9e63ac637f997745d84cf905bc'
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
for row in read(S/'candidate.json')['packages']:assert sha(R/row['path'])==row['sha256']
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
for name in ('candidate.json','views.json','motion-config.json'):shutil.copyfile(S/name,H/name)
s=(S/'launch-owned.ps1').read_text().replace('aaa100-beach-limestone','aaa101-beach-stone-delivery')
s=s.replace("'gates\\mcp\\aaa99-beach-light-delivery-1\\editor-process.json'","'gates\\mcp\\aaa100-beach-limestone-1\\editor-process.json'")
(H/'launch-owned.ps1').write_text(s)
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();s=s.replace("    if mode.startswith('BEACH_LIMESTONE1_'):","    if mode.startswith('BEACH_STONE_DELIVERY1_'):\n        sub='beach-stone-delivery-v001';mode=mode.removeprefix('BEACH_STONE_DELIVERY1_')\n    elif mode.startswith('BEACH_LIMESTONE1_'):");p.write_text(s)
for name in ('build-owned.ps1','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','prepare-motion-chain.py','capture-motion-runtime.ps1','verify-motion.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','restore-build-logs.ps1','select-build.py'):
 s=(P/name).read_text().replace('new-island-beach-light-1','new-island-scanned-beach-1').replace('runtime-beach-light-','runtime-beach-stones-').replace('aaa99-beach-light-package-1','aaa101-beach-stone-package-1')
 if name=='verify-cook.py':
  s=s.replace("cliff=read(H/'candidate.json')","cliff=read(H.with_name('beach-light-delivery-v001')/'candidate.json')")
  s=s.replace("graphs=[cliff['graph'],water['graph']]","beach=read(H.with_name('beach-limestone-v001')/'contact-candidate.json')\nfor row in read(H/'candidate.json')['packages']:\n required.add('SeaplaneVR/Content/'+row['path'].split('unreal/SeaplaneVR/Content/',1)[1]);assert sha(R/row['path'])==row['sha256']\ngraphs=[beach['graph'],cliff['graph'],water['graph']]")
 if name=='prepare-motion-chain.py':s=s.replace('aaa98-shore-motion-1','aaa100-pebble-motion-1').replace('beach-facing waterline path','close beach stone path')
 if name=='select-build.py':
  s=s.replace('new-island-lagoon-sunlight-1','new-island-beach-light-1').replace('with shoreline-aware reflected cliff caustics and sheltered water illumination','with scanned beach stones, matching contact shadows,shoreline-aware reflected cliff caustics and sheltered water illumination')
 (H/name).write_text(s)
s=(S/'verify-preservation.py').read_text().replace("'aaa99-beach-light-delivery-checkpoint/head-verified.json'):","'aaa99-beach-light-delivery-checkpoint/head-verified.json','aaa100-beach-limestone-checkpoint/head-verified.json'):");(H/'verify-preservation.py').write_text(s)
control=R/'gates/mcp/aaa101-beach-stone-package-1';control.mkdir();rows=[]
for name,digest in b['unrelated'].items():
 p=R/name;rows.append(dict(path=name,sha256=digest))
 if name.endswith('OpenOrder.log'):
  target=control/'preserved'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
print('AAA101 delivery prepared; source100 candidate and current selectors hash verified.')
