from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-stone-delivery-v001');S=H.with_name('composition-review-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(S/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA102 cliffside scale/contact candidate saved and freshly reviewed',saved=read(P/'production-manifest.json'))
assert b['parent']=='b4a8a06c042e035300488b6fe2ea045fcebaaab9'
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
c=read(S/'candidate.json');assert sha(Path(c['source']))==c['source_sha256'];assert sha(S/'source-manifest.json')==c['source_manifest_sha256']
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
for name in ('candidate.json','views.json','motion-config.json'):shutil.copyfile(S/name,H/name)
s=(S/'launch-owned.ps1').read_text().replace('aaa102-composition-review','aaa103-cliffside-delivery').replace("'gates\\mcp\\aaa101-beach-stone-delivery-1\\editor-process.json'","'gates\\mcp\\aaa102-composition-review-1\\editor-process.json'");(H/'launch-owned.ps1').write_text(s)
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();s=s.replace("    if mode.startswith('COMPOSITION_REVIEW1_'):","    if mode.startswith('CLIFFSIDE_DELIVERY1_'):\n        sub='cliffside-growth-delivery-v001';mode=mode.removeprefix('CLIFFSIDE_DELIVERY1_')\n    elif mode.startswith('COMPOSITION_REVIEW1_'):");p.write_text(s)
for name in ('build-owned.ps1','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','prepare-motion-chain.py','capture-motion-runtime.ps1','verify-motion.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','restore-build-logs.ps1','select-build.py'):
 s=(P/name).read_text().replace('new-island-scanned-beach-1','new-island-cliffside-growth-1').replace('runtime-scanned-beach-review-1','runtime-cliffside-review-1').replace('runtime-beach-stones-','runtime-cliffside-').replace('aaa101-beach-stone-package-1','aaa103-cliffside-package-1')
 if name=='verify-cook.py':s=s.replace("read(H/'candidate.json')['packages']","read(H.with_name('beach-stone-delivery-v001')/'candidate.json')['packages']")
 if name=='prepare-motion-chain.py':s=s.replace("[('waterline','aaa100-pebble-motion-1')]","[('wall','aaa102-fitted-motion-1')]").replace("pos=list(samples[lo]) if kind=='wall' else pos;",'').replace('close beach stone path','reviewed cliffside tree path')
 if name=='select-build.py':s=s.replace('new-island-beach-light-1','new-island-scanned-beach-1').replace('with scanned beach stones,','with23 smaller cliffside trees and corrected root contact,scanned beach stones,')
 (H/name).write_text(s)
s=(S/'verify-preservation.py').read_text().replace("'aaa101-beach-stone-delivery-checkpoint/head-verified.json'):","'aaa101-beach-stone-delivery-checkpoint/head-verified.json','aaa102-cliffside-growth-checkpoint/head-verified.json'):");(H/'verify-preservation.py').write_text(s)
control=R/'gates/mcp/aaa103-cliffside-package-1';control.mkdir();rows=[]
for name,digest in b['unrelated'].items():
 p=R/name;rows.append(dict(path=name,sha256=digest))
 if name.endswith('OpenOrder.log'):
  target=control/'preserved'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA102 —');note='''**AAA103 LIVE — integrate and package reviewed cliffside growth.**
Previous goal turn PROGRESS: AAA102 checkpointb4a8a06c saved/reviewed23 smaller trees and
three root-contact height corrections. H103=artifacts/islands/island_02/cliffside-growth-delivery-v001.
Fresh native save/reopen, packaged comparison and source/cook/archive verification next.
Current production620699fa and both new-island-scanned-beach-1 selectors remain baseline.
No new source authoring or asset imports are needed. Preserve accepted cliffs/caustics,
home,jetty,rocks,beach stones and gameplay; retain previous archive until replacement passes.

''';p.write_text(s[:a]+note+s[a:],encoding='utf-8')
print('AAA103 initialized; source candidate, previous delivery and unrelated files verified.')
