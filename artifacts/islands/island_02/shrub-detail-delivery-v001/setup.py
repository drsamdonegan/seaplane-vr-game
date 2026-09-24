from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('cliffside-growth-delivery-v001');S=H.with_name('shrub-detail-review-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(S/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA104 fine shrub source and native candidate saved and freshly reviewed',saved=read(P/'production-manifest.json'));assert b['parent']=='f356db263740f1524252259aba53993b9962c10b'
for name,digest in b['unrelated'].items():assert sha(R/name)==digest,name
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
c=read(S/'candidate.json');assert sha(Path(c['source']))==c['source_sha256'];(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
for name in ('candidate.json','views.json','motion-config.json'):shutil.copyfile(S/name,H/name)
s=(S/'launch-owned.ps1').read_text().replace('aaa104-shrub-detail','aaa105-shrub-delivery').replace('aaa103-cliffside-delivery-1','aaa104-shrub-detail-1');(H/'launch-owned.ps1').write_text(s)
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text().replace("    if mode.startswith('SHRUB_DETAIL1_'):","    if mode.startswith('SHRUB_DELIVERY1_'):\n        sub='shrub-detail-delivery-v001';mode=mode.removeprefix('SHRUB_DELIVERY1_')\n    elif mode.startswith('SHRUB_DETAIL1_'):");p.write_text(s)
for name in ('build-owned.ps1','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','prepare-motion-chain.py','capture-motion-runtime.ps1','verify-motion.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','restore-build-logs.ps1','select-build.py'):
 s=(P/name).read_text().replace('new-island-cliffside-growth-1','new-island-shrub-detail-2').replace('runtime-cliffside-','runtime-shrub-').replace('aaa103-cliffside-package-1','aaa105-shrub-package-1')
 if name=='prepare-motion-chain.py':s=s.replace('aaa102-fitted-motion-1','aaa104-shrub-motion-1').replace('reviewed cliffside tree path','reviewed shrub transition path')
 if name=='select-build.py':s=s.replace('new-island-scanned-beach-1','new-island-cliffside-growth-1').replace('world with23','world with finer intermediate foliage for1009shrubs and23')
 (H/name).write_text(s)
s=(S/'verify-preservation.py').read_text().replace("'aaa103-cliffside-delivery-checkpoint/head-verified.json'):","'aaa103-cliffside-delivery-checkpoint/head-verified.json','aaa104-shrub-detail-checkpoint/head-verified.json'):");(H/'verify-preservation.py').write_text(s)
control=R/'gates/mcp/aaa105-shrub-package-1';control.mkdir();rows=[]
for name,digest in b['unrelated'].items():
 p=R/name;rows.append(dict(path=name,sha256=digest))
 if name.endswith('OpenOrder.log'):
  dest=control/'preserved'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA104 —');note='''**AAA105 LIVE — integrate and deliver fine shrub foliage.**
Previous goal turn PROGRESS: AAA104 checkpointf356db26 saved/reviewed3 intermediateLOD assets.
H105=artifacts/islands/island_02/shrub-detail-delivery-v001. Integrate sixmesh references only;
preserve1009instance transforms/materials/custom data, accepted cliffs/caustics and gameplay.
Production530337ad and currentcliffside-growth-1 package remain baseline. Fresh save/reopen,
new package, close/broad runtime comparison and motion review next. Full NI-AAA active.

''';p.write_text(s[:a]+note+s[a:],encoding='utf-8');print('AAA105 initialized.')
