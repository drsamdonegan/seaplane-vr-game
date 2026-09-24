"""Version the established package/runtime pipeline for the reviewed sea substitution."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;P=H.with_name('woodland-delivery-v001');R=H.parents[3]
files=['build-owned.ps1','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','prepare-motion-chain.py','capture-motion-runtime.ps1','verify-motion.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','restore-build-logs.ps1','select-build.py']
for name in files:
 target=H/name;assert not target.exists();s=(P/name).read_text(encoding='utf-8').replace('new-island-understorey-1','new-island-lagoon-surface-1').replace('runtime-understorey-','runtime-lagoon-surface-').replace('aaa92-woodland-package-1','aaa94-lagoon-package-1')
 if name=='verify-cook.py':s=s.replace("read(H.with_name('coherent-offshore-v001')/'fields-manifest.json')['candidates']['CoastalEnvelope20']","read(H/'candidate.json')")
 if name=='prepare-motion-chain.py':
  s=s.replace("[('approach','aaa91-isolated-motion-1'),('close','aaa92-shrub-close-motion-1')]","[('entrance','aaa94-entrance-motion-1'),('waterline','aaa93-candidate-motion-2')]")
  s=s.replace("local=([0,245,45] if kind=='approach' else json.loads((H/'views.json').read_text())['shrubs_top']['target'])","local=json.loads((H/'motion-config.json').read_text())[kind]['aim']")
  s=s.replace('per approach/close descent','per entrance/waterline')
 if name=='verify-motion.py':s=s.replace("('approach','close')","('entrance','waterline')")
 if name=='select-build.py':s=s.replace('new-island-camp-geometry-1','new-island-understorey-1').replace('625actor world with420additional source-backed shrubs','625actor world with calmer lagoon surface,1757plants')
 target.write_text(s,encoding='utf-8')
 if name.endswith('.py'):compile(s,str(target),'exec')
p=H/'verify-preservation.py';s=p.read_text(encoding='utf-8').replace("b['saved']['map_sha256']","(read(H/'production-manifest.json') if (H/'production-manifest.json').exists() else b['saved'])['map_sha256']");p.write_text(s,encoding='utf-8')
control=R/'gates/mcp/aaa94-lagoon-package-1';assert not control.exists();control.mkdir();b=json.loads((H/'baseline.json').read_text(encoding='utf-8'));rows=[]
for name,digest in b['unrelated'].items():
 p=R/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,name;rows.append(dict(path=name,sha256=digest))
 if name.endswith('OpenOrder.log'):
  target=control/'preserved'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print('AAA94_PACKAGE_HELPERS_PREPARED')
