"""Version established delivery checks for reflected cliff light, retaining current water."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;P=H.with_name('lagoon-load-v001');R=H.parents[3]
files=['build-owned.ps1','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','prepare-motion-chain.py','capture-motion-runtime.ps1','verify-motion.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','restore-build-logs.ps1','select-build.py']
for name in files:
 target=H/name;assert not target.exists();s=(P/name).read_text(encoding='utf-8').replace('new-island-lagoon-surface-2','new-island-reflected-caustics-1').replace('runtime-lagoon-surface-','runtime-reflected-caustics-').replace('aaa94-lagoon-package-1','aaa95-caustics-package-1')
 if name=='verify-cook.py':
  s=s.replace("water=read(H/'candidate.json')","water=read(H.with_name('lagoon-load-v001')/'candidate.json')")
  s=s.replace("graphs=[water['graph']];", "cliff=read(H/'candidate.json');include(cliff['parent']);include(cliff['material']);include(cliff['recipe']['atlas'])\nfor texture in read(H/'inspection.json')['textures'].values():include(texture)\ngraphs=[cliff['graph'],water['graph']];")
 if name=='prepare-motion-chain.py':s=s.replace("('entrance','aaa94-entrance-motion-1')","('wall','aaa95-wall-motion-2')").replace('per entrance/waterline','per stationary wall/waterline')
 if name=='verify-motion.py':
  s=s.replace("('entrance','waterline')","('wall','waterline')").replace("assert len(visited)>=140,len(visited)","if kind=='wall':\n  assert len({tuple(p['position_cm']) for p in poses})==1 and len(visited)==1,'Stationary wall animation review must hold the exact camera'\n else:assert len(visited)>=140,len(visited)")
 if name=='select-build.py':s=s.replace('new-island-understorey-1','new-island-lagoon-surface-2').replace('with calmer lagoon surface,1757plants','with moving reflected cliff caustics,calmer lagoon surface,1757plants')
 target.write_text(s,encoding='utf-8')
 if name.endswith('.py'):compile(s,str(target),'exec')
s=(P/'verify-preservation.py').read_text(encoding='utf-8');start=s.index('added=');end=s.index('exceptions=',start);s=s[:start]+"assert (R/goal).read_text(encoding='utf-8')==before,'NI-D12 goal unchanged'\n"+s[end:];s=s.replace("'aaa93-lagoon-checkpoint/head-verified.json')","'aaa93-lagoon-checkpoint/head-verified.json','aaa94-lagoon-checkpoint/head-verified.json')");(H/'verify-preservation.py').write_text(s,encoding='utf-8')
control=R/'gates/mcp/aaa95-caustics-package-1';assert not control.exists();control.mkdir();b=json.loads((H/'baseline.json').read_text(encoding='utf-8'));rows=[]
for name,digest in b['unrelated'].items():
 p=R/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,name;rows.append(dict(path=name,sha256=digest))
 if name.endswith('OpenOrder.log'):
  target=control/'preserved'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
print('AAA95_PACKAGE_HELPERS_PREPARED')
